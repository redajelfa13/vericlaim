# LinkedIn post: draft

Not posted. Edit freely, and tag Marwa Hanini when you post it.

---

Marwa Hanini and I built VeriClaim for the AXA HackShield Graduate Hackathon 2026, and I just finished redesigning its web demo.

A car-insurance claim usually comes with a form, a photo, a voice statement and a repair estimate. VeriClaim reads all four and drafts a decision, and each part of that decision points back to the line it came from. If the sources disagree, or the claimant shares a bank account or a phone with past claims, the file goes to a person.

We compared our rules engine with a small local LLM (qwen2.5 7B) on 125 synthetic claims neither had seen before:

- Correct decisions: rules 64.0%, LLM 46.4%
- Correct routing (automatic, human review or fraud review): LLM 64.8%, rules 50.4%
- Fraud recall at the 0.5 threshold: LLM 22.2%, rules 0%

The LLM won two of the three. Our rules found no fraud at the official threshold, and their routing was worse than always picking the most common route. I learned more from that than from the parts that worked.

On photos, retraining our YOLO damage detector raised mAP50 from 0.168 to 0.471 on 2,322 test photos.

This is a prototype built on synthetic data, not a real insurance tool. Every decision it makes is a draft for a human to review.

Live demo: https://redajelfa13.github.io/vericlaim/
Code: https://github.com/redajelfa13/vericlaim

Thanks to Marwa for the data and evaluation side: the extractors, the synthetic data, the held-out set and the attack benchmark.
