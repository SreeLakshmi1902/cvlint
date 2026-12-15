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

## Re-baseline (10 Dec): aliases + two-pass pairing

| Run                                                    | Recall | Precision | Verdict acc |
| ------------------------------------------------------ | ------ | --------- | ----------- |
| 8 Dec original                                         | 0.792  | 0.415     | 0.779       |
| 10 Dec aliases                                         | 0.817  | 0.471     | 0.755       |
| 10 Dec aliases + pairing                               | 0.817  | 0.439     | 0.745       |
| Results: eval_20261210_114351.json (current baseline). |        |           |             |

- Run-to-run noise = ±0.03 on 5 jobs × 3 runs; extraction count varies widely
  (job 03: 4/11/5 requirements). Only large, consistent effects are detectable.
- Pairing checked by hand: no wrong pairs; strictness holds.

## Section filter (15 Dec)

Plural matching + keyword hint + section filter:
precision 0.478 -> 0.714, recall 0.817 -> 0.708, verdict acc 0.753, evidence 0.810.

- Recall drop: requirements quoted from duties/header lines while also listed in
  the requirements section (job 03: 5 misses; job 02 run 2: C#/.NET/Azure/GitHub
  quoted from the header). Fix: keep if the name appears in the requirements section.
- Keyword hint misled: "agent frameworks" -> "agent" matched "Multi-Agent Systems";
  verdict "Microsoft Foundry: met".
- Job 01 Python "met" 3/3; watch whether the hint biases years requirements.
  Results: eval_20261215_155313.json
