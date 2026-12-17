# Report sources (markdown)

The PDF report follows the 13 sections of the AXA email. These files are the source of the PDF.
Rule: every number comes from `results/`, `docs/decisions.md` or the test suite; nothing is estimated.

| Section | File | Content |
| --- | --- | --- |
| 1 Team table | [01-team.md](01-team.md) | members and roles |
| 2 Project description | [02-project-description.md](02-project-description.md) | problem, goal and scope |
| 3 Architecture and workflow | [03-architecture-and-workflow.md](03-architecture-and-workflow.md) | pipeline, arbiter rules and error states |
| 4 Datasets and sources | [04-datasets-and-sources.md](04-datasets-and-sources.md) | synthetic pack, held-out set, audio and history data |
| 5 Models, algorithms, technologies | [05-models-algorithms-technologies.md](05-models-algorithms-technologies.md) | rules, retrieval, speech recognition and libraries |
| 6 Modifications to the starter project | [06-modifications-to-the-starter-project.md](06-modifications-to-the-starter-project.md) | starter files changed and files added |
| 7 Test cases and protocol | [07-test-cases-and-protocol.md](07-test-cases-and-protocol.md) | tests, evaluation protocol and attack benchmark |
| 8 Results and metrics | [08-results-and-metrics.md](08-results-and-metrics.md) | dev, held-out baseline v1 (`reports/metrics.json`), attack bench |
| 9 Examples: correct, errors, false positives | [09-examples.md](09-examples.md) | dev, attack benchmark, 3 held-out examples from baseline v1 |
| 10 Fraud-detection performance | [10-fraud-detection-performance.md](10-fraud-detection-performance.md) | dev, held-out baseline v1, rings (dev + second set) |
| 11 Decision accuracy and human-review rate | [11-decision-accuracy-and-human-review-rate.md](11-decision-accuracy-and-human-review-rate.md) | dev, held-out baseline v1 |
| 12 Processing time, cost and limitations | [12-processing-time-cost-and-limitations.md](12-processing-time-cost-and-limitations.md) | dev, held-out baseline v1, Whisper small vs base |
| 13 Challenges and future improvements | [13-challenges-and-future-improvements.md](13-challenges-and-future-improvements.md) | difficulties met and next steps |
| Appendix A (after section 13, supports section 12) | [appendix-a-business-impact.md](appendix-a-business-impact.md) | measured numbers and labelled assumptions |
| Executive summary (one page, outside the 13 sections) | [executive-summary.md](executive-summary.md) | measured numbers only |
| Demo guide (not a report section) | [demo-script.md](demo-script.md) | steps, commands and expected outputs |

The report describes what is implemented and tested today. Items that are only planned are marked "planned".
