# Plan: speech-to-text for Moroccan Darija

Branch `improve/whisper-darija`. I wrote this plan before running any model. The time box is about 3 hours on one
laptop (RTX 4060 with 8 GB, with limits of 7 GB VRAM, 6 GB RAM and 85 °C).

## What exists today

- `extractors/audio.py` takes a *transcriber* (path to text). `VERICLAIM_ASR=transcript` (the default) reads the
  `.txt` file next to the audio. `VERICLAIM_ASR=whisper` runs faster-whisper (`extractors/whisper_asr.py`): model
  `VERICLAIM_WHISPER_MODEL` (default `small`), int8 on the CPU, greedy decoding, language `VERICLAIM_ASR_LANGUAGE`
  (default `en`).
- The rules then read a date, an amount, and the sides of the car from the text, in French and English words only. A
  transcript in Arabic script gives a transcript evidence and little else. This branch improves the transcript only,
  not the rules that read it.
- `wer.py` counts Latin letters and digits only, so an Arabic transcript scores as empty. Darija needs its own
  normaliser.

## Candidates (only models found on the Hugging Face Hub on 2026-12-23, licence checked)

| Model | Base | Licence | Weights |
| --- | --- | --- | --- |
| Stock Whisper tiny, base, small, medium (faster-whisper, `language="ar"`) | — | MIT | 0.08–1.5 GB |
| `C-Ilyas/whisper-base-darija` | whisper-base | Apache-2.0 | 0.29 GB |
| `ychafiqui/whisper-small-darija` | whisper-small | Apache-2.0 | 0.97 GB |
| `amineouaki/whisper-small-darija-combined` | whisper-small | Apache-2.0 | 0.54 GB |
| `KandirResearch/Whisper-Small-Darija` | whisper-small | Apache-2.0 | 0.97 GB |
| `ychafiqui/whisper-medium-darija` | whisper-medium | Apache-2.0 | 3.06 GB, only if disk and time allow |

Not used:

- `eliem/whisper-medium-darija-ct2` and `maghreb-ai-research/whisper-small-darija` state no licence.
- `anaszil/whisper-large-v3-turbo-darija` (MIT) is an adapter on large-v3-turbo. That is too big to ship as the
  laptop backend, so I test it only if time is left.
- The disk has 14 GB free, so I delete each model after measuring it unless it is kept.

## Data

- **Test split: `Morocco-MITNRA-Labs/DarijaCS-asr-eval`, part DarijaCS-Prism** (CC BY 4.0, commercial use allowed,
  119 MB). It holds real recorded speech, so it is never committed and never trained on. Its card asks for exposure
  to be disclosed: neither the audio nor the references are used for training, tuning or model selection.
- **Development split for choosing a model and its settings: DarijaCS-Probe** (same licence, 53 MB, a separate
  part). The card asks for the two parts to be reported separately, and they are.
- **Training, only if a fine-tune is tried: `adiren7/darija_speech_to_text`** (Apache-2.0, 1.6 GB). I check it does
  not overlap DarijaCS.
- **Synthetic set: `data/darija_v1/`**, at least 20 short car-claim statements in Darija that I write myself, with a
  reference transcript each. The speech comes from a text-to-speech model, not a person. The audio is kept under
  5 MB in total and hashed in a manifest.
- Nothing over 5 GB is downloaded without asking. No dataset or weight file is committed. Weights live outside the
  repository, in `~/vericlaim-models/`.

## Measurement

- WER and CER after the same normalisation for every system:
  - Arabic diacritics and tatweel removed;
  - alef forms unified, ى to ي and ة to ه;
  - Arabic-Indic digits converted to ASCII;
  - punctuation removed and Latin text lower-cased.
- Speed is the real-time factor on the GPU (fp16, one clip at a time). The model kept is also timed on the CPU
  (int8), the way the pipeline runs it.
- `scripts/darija_asr_eval.py` writes `reports/darija_asr.json`, with every number, the settings and the clip counts.

## Fine-tune (only if the best public model leaves clear room)

- LoRA (or a small full fine-tune) of whisper-small or whisper-base, in fp16 on the GPU, with a small batch and
  gradient accumulation.
- A checkpoint is saved every few hundred steps and training resumes from it. Training runs in short chunks, and the
  GPU temperature is checked between chunks.
- It is compared with the baseline on the same Prism split. It is never trained on DarijaCS.

## Backend

- `VERICLAIM_ASR=whisper-darija` runs the kept model, converted to CTranslate2, with language `ar`, from
  `VERICLAIM_DARIJA_MODEL` (a folder outside the repository).
- If the model is missing, the claim falls back to the default engine, and this is noted.
- The default stays `transcript`. A test proves that the development claims get the same decisions, scores and
  routes with the flag unset.

## Results (2026-12-23, `reports/darija_asr.json`)

Corpus WER (95 % bootstrap interval over clips) and CER, all after the same normalisation. Decoding: language `ar`,
greedy, fp16 on the RTX 4060. RTF is decoding time divided by audio time.

| Model | Prism WER (test, 357 clips) | Prism CER | Probe WER (dev, 109) | Synthetic WER (24) | GPU RTF (Prism) |
| --- | --- | --- | --- | --- | --- |
| Stock tiny | 101.4 % [98.1–105.3] | 57.6 % | 127.3 % | 78.2 % | 0.008 |
| Stock base | 100.1 % [95.9–105.1] | 53.1 % | 120.6 % | 72.0 % | 0.011 |
| Stock small | 80.9 % [78.5–83.6] | 40.4 % | 107.9 % | 62.2 % | 0.020 |
| Stock medium | 73.8 % [70.7–77.4] | 38.9 % | 85.1 % | 57.0 % | 0.052 |
| `C-Ilyas/whisper-base-darija` | 145.9 % | 96.9 % | 161.7 % | 208.8 % | 0.014 |
| `KandirResearch/Whisper-Small-Darija` | 88.5 % [84.2–93.5] | 65.3 % | 84.3 % | 59.6 % | 0.020 |
| **`ychafiqui/whisper-small-darija` (kept)** | **54.4 % [52.8–56.2]** | **29.3 %** | 57.0 % | 63.2 % | 0.019 |
| ychafiqui + my LoRA, 150 steps | 54.1 % [52.5–55.9] | 29.4 % | 56.4 % | 62.2 % | 0.021 |
| ychafiqui + my LoRA, 300 steps | not run (worse on dev) | | 58.5 % | | |

On the CPU in int8, the way the pipeline runs it, the kept model scores 58.0 % on Probe and runs at an RTF of 0.25,
about 4 times faster than real time. Stock small on the CPU scores 95.1 %.

### How the model was chosen

The model was chosen on Probe, the development split. I wrote the decision down before scoring the fine-tune on
Prism. The LoRA at 150 steps beat ychafiqui on Probe by 0.7 points over 109 clips, which is within noise. The public
model can be rebuilt with one command, so it is the one kept. The fine-tune is reported but not shipped.

### What the scores show

- A WER above 100 % means extra words. Stock tiny and base loop and repeat. Base Darija is Algerian
  (`C-Ilyas`, its card says so), so it does badly on Moroccan speech.
- `KandirResearch/Whisper-Small-Darija` was trained on `DarijaTTS-clean`, which is text-to-speech audio. It does
  better on my synthetic set than on real speech, so the synthetic set favours models trained on synthetic voices
  and was not used to choose.
- My synthetic set is read by an Arabic voice that adds vowel endings ("البارحي" for "البارح"), so every model's
  WER on it is high. Its CER (18–26 %) is closer to the truth.
- DarijaCS mixes in French and English words written in Latin script. With `language="ar"`, Whisper writes them in
  Arabic script, and each one counts as an error. This costs every model the same.

### Fine-tune

- LoRA (r 32, q and v projections, 3.5 M trainable parameters) on top of `ychafiqui/whisper-small-darija`.
- Data: the first training shard of `adiren7/darija_speech_to_text` (1,446 clips, Apache-2.0). No text overlaps
  DarijaCS: there are 0 exact matches and 0 shared 8-word runs.
- Settings: fp16, batch 4 × 4 accumulation, learning rate 1e-4, 300 steps in two chunks of 150, with a checkpoint
  every 50 steps.
- Peak use was 4.45 GB of VRAM allocated by PyTorch (6.4 GB in nvidia-smi), at 55–68 °C.
- The training loss went from 0.40 to 0.34. Probe improved at 150 steps and got worse at 300.
- The base model already starts at a low loss on this data, so more of the same data adds little. A real gain would
  need recorded claim-style Darija.

### GPU time

- About 19 minutes of decoding, about 15 minutes of training, and a few minutes of merging and converting.

### Not measured

- Real claim calls, phone-quality audio, and other speakers' accents beyond DarijaCS.
- Whether the rules extract the right facts from a Darija transcript. They read French and English only, so they
  mostly don't.
- Stock large-v3 and `anaszil/whisper-large-v3-turbo-darija`: too big for the CPU backend, and not tried within the
  time box.
- `ychafiqui/whisper-medium-darija`: 3 GB with slow downloads here, not tried.
- `amineouaki/whisper-small-darija-combined` turned out to be a wav2vec2 CTC model despite its name, so it is not a
  Whisper model and was dropped.
