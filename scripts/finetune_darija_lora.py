"""LoRA fine-tune of a Whisper model on Darija speech, in short resumable chunks on one laptop GPU.

    python scripts/finetune_darija_lora.py train --base ~/vericlaim-models/hf/ychafiqui-small --name ft-small --steps 600 --chunk 150
    python scripts/finetune_darija_lora.py merge --base ~/vericlaim-models/hf/ychafiqui-small --name ft-small

Training data: `adiren7/darija_speech_to_text` (Apache-2.0), the parquet shards under `$VERICLAIM_DARIJA_TRAIN`
(default ~/vericlaim-data/adiren7/data/train-*.parquet). DarijaCS is never read here. Everything is written to
`~/vericlaim-models/lora/<name>`, outside the repository: a checkpoint (adapter, optimizer, step, data order) every
50 steps, so a crash loses at most 50 steps and `train` resumes. A run stops after `--chunk` steps, when the GPU is
above 85 C, or when PyTorch holds more than 7 GB of GPU memory. fp16 autocast with a gradient scaler, batch 4 with
4 accumulation steps.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import random
import subprocess
import sys
from pathlib import Path

MODELS = Path.home() / "vericlaim-models"
TRAIN = Path(os.environ.get("VERICLAIM_DARIJA_TRAIN", Path.home() / "vericlaim-data" / "adiren7" / "data"))
MAX_TEMP_C, MAX_VRAM_GB, SAVE_EVERY = 85, 7.0, 50
BATCH, ACCUMULATE, LR, SEED = 4, 4, 1e-4, 20261223


def _temperature() -> int:
    out = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
                         capture_output=True, text=True, check=True).stdout
    return int(out.split()[0])


def _clips() -> list[tuple[bytes, str]]:
    import pyarrow.parquet as pq
    rows = []
    for shard in sorted(TRAIN.glob("train-*.parquet")):
        for r in pq.read_table(shard, columns=["audio", "text"]).to_pylist():
            if r["text"] and r["text"].strip():
                rows.append((r["audio"]["bytes"], r["text"].strip()))
    return rows


def train(base: Path, name: str, steps: int, chunk: int) -> int:
    import torch
    from faster_whisper.audio import decode_audio
    from peft import LoraConfig, PeftModel, get_peft_model
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    out = MODELS / "lora" / name
    ckpt = out / "checkpoint"
    processor = WhisperProcessor.from_pretrained(base)
    processor.tokenizer.set_prefix_tokens(language="arabic", task="transcribe")
    model = WhisperForConditionalGeneration.from_pretrained(base).cuda()
    model.config.forced_decoder_ids = None
    if (ckpt / "state.json").exists():
        model = PeftModel.from_pretrained(model, ckpt, is_trainable=True)
        state = json.loads((ckpt / "state.json").read_text())
    else:
        model = get_peft_model(model, LoraConfig(r=32, lora_alpha=64, lora_dropout=0.05,
                                                 target_modules=["q_proj", "v_proj"]))
        state = {"step": 0, "losses": []}
    model.print_trainable_parameters()
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
    scaler = torch.amp.GradScaler("cuda")
    if (ckpt / "optimizer.pt").exists():
        saved = torch.load(ckpt / "optimizer.pt", map_location="cuda")
        optimizer.load_state_dict(saved["optimizer"])
        scaler.load_state_dict(saved["scaler"])
    clips = _clips()
    order = list(range(len(clips)))
    random.Random(SEED).shuffle(order)
    start_token = model.config.decoder_start_token_id
    model.train()
    stop = min(steps, state["step"] + chunk)
    while state["step"] < stop:
        if state["step"] % 20 == 0 and _temperature() > MAX_TEMP_C:
            print("GPU above 85 C: stopping; rerun to resume", file=sys.stderr)
            break
        for _ in range(ACCUMULATE):
            k = state.get("cursor", 0)
            batch = [clips[order[(k + i) % len(order)]] for i in range(BATCH)]
            state["cursor"] = k + BATCH
            audio = [decode_audio(io.BytesIO(b), sampling_rate=16000)[: 30 * 16000] for b, _ in batch]
            features = processor.feature_extractor(audio, sampling_rate=16000, return_tensors="pt").input_features.cuda()
            labels = processor.tokenizer([t for _, t in batch], return_tensors="pt", padding=True, truncation=True,
                                         max_length=448)
            ids = labels.input_ids.masked_fill(labels.attention_mask == 0, -100)
            if (ids[:, 0] == start_token).all():
                ids = ids[:, 1:]  # the model puts the start token back when it shifts the labels
            with torch.autocast("cuda", dtype=torch.float16):
                loss = model(input_features=features, labels=ids.cuda()).loss / ACCUMULATE
            scaler.scale(loss).backward()
        lr = LR * min(1.0, (state["step"] + 1) / 50)
        for group in optimizer.param_groups:
            group["lr"] = lr
        scaler.step(optimizer)
        scaler.update()
        optimizer.zero_grad(set_to_none=True)
        state["step"] += 1
        state["losses"].append(round(loss.item() * ACCUMULATE, 4))
        if torch.cuda.max_memory_allocated() / 2**30 > MAX_VRAM_GB:
            print("more than 7 GB of GPU memory: stopping", file=sys.stderr)
            break
        if state["step"] % SAVE_EVERY == 0 or state["step"] == stop:
            model.save_pretrained(ckpt)
            torch.save({"optimizer": optimizer.state_dict(), "scaler": scaler.state_dict()}, ckpt / "optimizer.pt")
            (ckpt / "state.json").write_text(json.dumps(state))
            recent = state["losses"][-SAVE_EVERY:]
            print(f"step {state['step']}: loss {sum(recent) / len(recent):.3f}, "
                  f"vram {torch.cuda.max_memory_allocated() / 2**30:.2f} GB, {_temperature()} C", flush=True)
    return 0


def merge(base: Path, name: str) -> int:
    from peft import PeftModel
    from transformers import WhisperForConditionalGeneration, WhisperProcessor

    out = MODELS / "lora" / name
    model = PeftModel.from_pretrained(WhisperForConditionalGeneration.from_pretrained(base), out / "checkpoint")
    merged = out / "merged"
    model.merge_and_unload().save_pretrained(merged)
    WhisperProcessor.from_pretrained(base).save_pretrained(merged)
    print(merged)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["train", "merge"])
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--chunk", type=int, default=150)
    args = parser.parse_args()
    base = args.base.expanduser()
    return train(base, args.name, args.steps, args.chunk) if args.command == "train" else merge(base, args.name)


if __name__ == "__main__":
    sys.exit(main())
