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
