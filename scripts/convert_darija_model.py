"""Download a Whisper model from the Hugging Face Hub and convert it to CTranslate2 for faster-whisper.

    python scripts/convert_darija_model.py ychafiqui/whisper-small-darija ychafiqui-small

Writes `~/vericlaim-models/ct2/<name>` (float16; faster-whisper can still load it as int8 on the CPU) and keeps the
downloaded copy in `~/vericlaim-models/hf/<name>` for fine-tuning. `repo` can also be a local folder. Weights
never go into the repository. A model published without tokenizer files gets the stock Whisper tokenizer, which
every multilingual Whisper size shares.
"""
from __future__ import annotations

import sys
from pathlib import Path

MODELS = Path.home() / "vericlaim-models"
KEEP = ["*.json", "*.txt", "model.safetensors"]


def convert(repo: str, name: str) -> Path:
    import ctranslate2
    from huggingface_hub import snapshot_download
    from transformers import WhisperTokenizerFast

    local = Path(repo).expanduser()  # a merged fine-tune on disk, or a Hub repository
    source = local if local.is_dir() else Path(snapshot_download(repo, local_dir=MODELS / "hf" / name, allow_patterns=KEEP))
    if not (source / "tokenizer.json").exists():
        tokenizer = WhisperTokenizerFast.from_pretrained(source if (source / "vocab.json").exists() else "openai/whisper-small")
        tokenizer.save_pretrained(source)
    if not (source / "preprocessor_config.json").exists():
        raise SystemExit(f"{repo}: no preprocessor_config.json")
    out = MODELS / "ct2" / name
    ctranslate2.converters.TransformersConverter(str(source), copy_files=["tokenizer.json", "preprocessor_config.json"],
                                                 low_cpu_mem_usage=True).convert(str(out), quantization="float16", force=True)
    return out


if __name__ == "__main__":
    print(convert(sys.argv[1], sys.argv[2]))
