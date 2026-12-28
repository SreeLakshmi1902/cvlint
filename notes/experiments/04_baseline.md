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

## Section filter + rescue (15 Dec)

Results: eval_20261215_165159.json
recall 0.783, precision 0.723, verdict acc 0.702, evidence 0.830
(macro: recall 0.772, precision 0.752, verdict 0.716)

- vs 10 Dec baseline: precision +0.25, recall - 0.03 (within noise). First clear improvement.
- Rescue restored job 02's C#/.NET/Azure/GitHub and most of job 03 (run 1).
- Remaining: extraction sometimes returns 3 - 5 requirements (jobs 03, 05);
  Microsoft Foundry "met" in 3/3 runs (keyword hint via "agent" in Multi-Agent Systems);
  GitHub and soft skills judged generously; or-list split with separate quotes (job 05).

Under Investigation

## Adjacency merge + full-match hint (18 Dec)

Results: eval_20261218_121934.json
recall 0.725, precision 0.763, verdict acc 0.828, evidence 0.426 (under investigation)

- Adjacency merge works: no split tool extras in job 05.
- Rescue missed "API" because the requirements text says "APIs" (plural) -> fix.
- Verdict accuracy partly a composition effect (fewer soft skills extracted).
- Microsoft Foundry still met/partial in 2/3 runs despite the hint fix.

## 18 Dec: adjacency merge + full-match hint + plural rescue

Valid run: eval_20261218_140057 (5 jobs x 3 runs, old resume)

| Metric            | 15 Dec | 18 Dec |
| ----------------- | ------ | ------ |
| Recall            | 0.783  | 0.783  |
| Precision         | 0.723  | 0.686  |
| Verdict accuracy  | 0.702  | 0.787  |
| Evidence accuracy | 0.830  | 0.769  |

- Verdict accuracy +0.085 (beyond +/- 0.03 noise); Microsoft Foundry wrong 1/3 runs (was 3/3).
- Precision -0.04: extraction splits rows (security / maintainability / production support;
  guardrails / evaluation / observability).
- Evidence errors: some look like label gaps (education_3, experience_3, experience_9);
  summary_1 cited 5 times (needs a rule); GitHub cited via Copilot bullets.

Invalid runs: eval_20261218_121934, _131454, _134622 used the new resume, so chunk IDs
no longer matched the labels (evidence accuracy dropped to ~0.44). Lesson: freeze the
evaluation resume.

## 19 Dec: label fixes, summary excluded from evidence, soft-skills rule

### Changes

1. Labels (after reviewing evidence errors; see notes/labels/03.md, 05.md):
   - 03 "Building software, automation or data solutions": + experience_9
   - 03 "Communication and collaboration": + experience_3
   - 05 "Recent IT or Computer Science degree": + education_3 (only chunk under the
     Integrated MSc in Software Systems)
2. pipeline.py: `retrieve_evidence(..., skip_sections=("summary",))`. The summary is the
   candidate's own claim; the prompt already said to prefer other bullets, but the model
   still cited summary_1 in 5 runs, so this is now enforced in code. Checked first that
   chunks carry `context` (role/degree heading) and that build_evidence_block shows it,
   so degree and role information is not lost.
3. VERDICT_PROMPT: soft skills are shown by activities (documentation, demos, videos,
   facilitating -> communication; teamwork -> collaboration), with "partial" if only one
   part is shown.

### Results (5 jobs × 3 runs, frozen old resume)

| Metric            | 18 Dec | 19 Dec (1+2) | 19 Dec (1+2+3) |
| ----------------- | ------ | ------------ | -------------- |
| Recall            | 0.783  | 0.783        | 0.767          |
| Precision         | 0.686  | 0.667        | 0.780          |
| Verdict accuracy  | 0.787  | 0.798        | 0.783          |
| Evidence accuracy | 0.769  | 0.940        | 0.902          |

Runs: eval_20261219_190452 (1+2), eval_20261219_200032 (1+2+3)

### Findings

- Evidence accuracy +0.13 to +0.17. Caveat: label fixes and the summary exclusion were
  applied together, so the gain cannot be split between them; part of it comes from
  widening the answer key after seeing model output.
- Regression: Communication (job 05) went from correct to wrong in 3/3 runs once the
  summary was excluded; the model had been relying on the summary's wording.
- The soft-skills rule recovered only 1/3 and did not make job 02 soft skills more
  generous. Other changes are within ±0.03 noise (precision varies with extraction).
- Root cause is retrieval: for "excellent verbal and written communication", the best
  bullets (experience_3 documentation, experience_5 hackathon) are not in the candidates.
  Rule kept (harmless); retrieval gap logged.

### Open issues added

- Soft-skill requirements don't retrieve activity bullets (possible fix: query expansion).
- certifications_2 to _4 have no context (not linked to the ML Specialization).
- GitHub still cited via Copilot bullets.


Resume header (location, work rights) is not chunked, so work-rights requirements can't be judged by cvlint (found labelling job 22).
