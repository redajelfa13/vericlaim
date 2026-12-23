# VeriClaim: executive summary

**Team Copy Paste FC · AXA HackShield Graduate Hackathon 2026, Data & AI challenge.** Prototype, not a real insurance decision; all claim data is synthetic.

**The problem.** A claims handler gets a car claim made of a form, a repair estimate, a photo and sometimes a voice statement. Reading them all takes time, and the contradictions between them are what matter most.

**What we built.** VeriClaim reads the four sources and proposes `covered`, `not_covered` or `undetermined`, and a route: `automatic`, `human_review` or `fraud_review`. Five deterministic rules decide, from an evidence store only. Every decision cites the evidence and the contract clauses it rests on, and the claim file shows the path Decision, Rule, Evidence, Source down to the quoted line. It also shows what would change the decision, a customer letter (English or French) that never mentions fraud, and a hash-chained audit log that detects edits. Learned parts (Whisper for speech, BM25 for clauses) only produce evidence; they never decide. It runs on a laptop CPU with no API key.

**What it does on a hard case.** In the demo claim, the form says the car was hit on the right, while the photo and the repair estimate say front-left and the voice statement says left. The claim also shares a bank account and a phone number with 3 past claims, all linked to each other: a fraud ring. The fraud score is 0.90 and the claim goes to a person, who is told why. It is never refused automatically.

**Latest results (v2).** 125 new synthetic claims, written by an AI assistant and frozen before either system ran on them: the unchanged rules engine against a small local LLM (`qwen2.5:7b-instruct`, zero-shot).

| 125 new claims | Rules engine | Local LLM |
| --- | --- | --- |
| Decisions correct | 64.0% | 46.4% |
| Routes correct | 50.4% | 64.8% |
| Fraud recall at 0.5 (27 positives) | 0% | 22.2% |

The LLM routes more claims correctly and finds some fraud at the official threshold, where the rules' score finds none. The rules decide more claims correctly. Their estimate reader misses new wording, and their route accuracy is below always answering the most frequent route (59.2%). The optional real-photo detector reaches mAP50 0.471, against 0.168 for the old one.

**First version** (56 held-out synthetic claims, worded like the data the rules were written against; run once; `reports/metrics.json`).

| | |
| --- | --- |
| Decisions correct | 100% (56 of 56) |
| Routes correct | 94.6% |
| Citations that do not exist / decisions without a citation | 0% / 0% |
| Photo and voice contradictions caught | 3 of 3 and 3 of 3, no false alarm |
| Time per claim, API cost per claim | 4.2 ms mean on a laptop CPU, 0 EUR |
| Claims that reach a person on the fraud route | 9 of the 12 labelled high-risk, 3 false alarms |
| Robustness: 12 kinds of attack, 230 variants | 230 of 230 handled, no crash |
| Tests | 767 tests, all passing on Linux (a few skip on a machine without a browser, the speech model or the optional installs), 96% line coverage of the pipeline code |

**What it does not do well.** The fraud score alone, at its fixed threshold of 0.5, finds only 2 of the 12 high-risk held-out claims (it is precise but misses most); 9 of them reach fraud review through the route and the other 3 go to human review, so a person sees all 12. The data is synthetic and the sets are small (4 dev, 56 held-out), the fraud-ring check is perfect only as a development result on a history written by the rules' author (3 of 3 rings found, `reports/ring_metrics.json`); on a second set of 42 claims (written and labelled by the team (Reda Jelfa, Marwa Hanini); written by the team, separately from the dev claims, but by the same people who wrote the rules, so it is not fully independent), 2 of 3 rings found, precision 57.1 %, recall 66.7 % (`reports/ring_metrics_independent.json`). Photos are drawings and the voice is text-to-speech. Whisper "small" hears the year wrongly in some statements, so a voice conflict only sends a claim to a person. We say these limits in the report and in the demo.

**Why trust it.** Each claim can be traced to its source, every number on screen comes from a file in the repository, held-out and development numbers are kept apart, the held-out run was done once, and one command rebuilds everything that can be rebuilt (`scripts/reproduce.sh` or `scripts/reproduce.ps1`).

**Next steps.** Real photos and scanned PDFs, a bigger labelled set from people who did not write the rules, a calibrated fraud score, a reviewer feedback loop from the override rate, and a bias review on real data.
