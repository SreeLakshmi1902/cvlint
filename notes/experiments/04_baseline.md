
# Experiment 04: First baseline on 5 labelled jobs (8 Dec)

Setup: labels 01-05 (all development set), 3 runs each, gpt-oss-20b on Bedrock.
Results file: evaluation/results/eval_20261208_174101.json

| Metric            | Micro | Macro |
| ----------------- | ----- | ----- |
| Recall            | 0.792 | 0.767 |
| Precision         | 0.415 | 0.483 |
| Verdict accuracy  | 0.779 | 0.755 |
| Evidence accuracy | 0.723 |       |

Failures: 0. Time per analysis: 5-14 s (first run 18.7 s, cold start).

Findings:

- Several missed/extra pairs were name mismatches in the harness (Copilot,
  API, system design, degree in IT...) -> recall/precision understated.
  Fix: add true-synonym aliases to labels, then re-baseline.
- Real issues: over-extraction (split "or" lists; responsibilities extracted);
  systematic verdict errors (GitHub, curiosity, AI tools, Zapier);
  unstable verdicts (Python 04, Australian experience, problem solving).
