# Synthetic Darija statements v1 (24 car-claim statements)

These statements were written by hand on 2026-12-23 for `improve/whisper-darija`. Each one is a short invented
car-claim statement in Moroccan Darija, in Arabic script, with no real person, place or claim. `statements.json`
holds the reference transcript of each one.

The audio is not in the repository, and `.gitignore` keeps any audio file in this folder out of it. `scripts/generate_darija_statements.py` speaks the statements with
`facebook/mms-tts-ara`, which is licensed CC BY-NC 4.0 (non-commercial), into `~/vericlaim-data/darija_v1_audio`.
On the CPU the run is deterministic, so a new run gives the same files: `AUDIO.sha256` lists their hashes
(`sha256sum -c AUDIO.sha256` in the audio folder).

The voice is a Modern Standard Arabic text-to-speech voice reading Darija text. It sounds clean and unlike a real
Moroccan speaker, so a score on this set says little about real calls. The real-speech test is DarijaCS-Prism (see
`docs/plans/whisper-darija.md`).
