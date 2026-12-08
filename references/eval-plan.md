# Eval plan

An eval is the test suite for a model feature. Without one, every prompt change is a guess.

## 1. Build the set

| Step | What to do | Size guide |
|---|---|---|
| Collect | Pull real inputs from logs, tickets or user interviews. Synthetic cases only fill gaps. | 50 to 200 cases for a first version |
| Stratify | Tag each case by type: common, edge, out of scope, adversarial | Keep at least 10 percent adversarial |
| Label | Write the gold answer. Two people label 20 percent of cases; record disagreements. | Agreement above 0.85 before trusting the labels |
| Freeze | Save as `evals/<task>.v1.jsonl`. New cases go in v2, never into v1. | One file per version |

Each line of the JSONL holds `id`, `input`, `gold`, `tags` and `source`.

## 2. Pick metrics that match the output

| Output type | Metric | Notes |
|---|---|---|
| Classification | macro F1, per-class recall | Report per class, the big class hides the small ones |
| Extraction | field exact match, field-level F1 | Normalise units and dates before comparing |
| Free text | rubric score by judge, plus human spot check | Judge needs calibration (see section 4) |
| Retrieval-backed answers | groundedness, citation correctness | Check the cited span, not only the citation id |
| Actions (tool calls) | correct tool, correct arguments, no unsafe call | Score the whole call, not the text around it |

Always add operational metrics next to quality: p50 and p95 latency, cost per request, schema failure rate, timeout rate.

## 3. Worked numbers

Baseline for a supplier-email extractor, measured on eval v3 (120 cases):

| Method | Field exact match | p50 | p95 | Cost per request |
|---|---|---|---|---|
| Regex rules | 0.71 | 2 ms | 6 ms | 0 |
| Zero-shot prompt | 0.81 | 0.9 s | 2.4 s | 0.3 cents |
| Prompt with schema and 2 examples | 0.94 | 1.0 s | 2.6 s | 0.4 cents |

Target set before the run: exact match at least 0.92, p95 under 3 s, cost under 1 cent. The third row passes. The first row is kept as the fallback because it costs nothing and runs in 6 ms.

Cost check: 0.4 cents times 60,000 requests a month equals 240 USD a month, which goes in the design doc.

## 4. Judges

Use an LLM judge only when no exact gold exists. Calibrate it first:

1. Score 50 cases yourself using the rubric. Write the scores down before reading the judge output.
2. Run the judge on the same 50 cases.
3. Report agreement, for example "44 of 50, 88 percent". Also list the 6 disagreements and read them.
4. Fix the rubric if agreement is below 0.8. Re-run.
5. Re-check the judge on a fresh 20 cases after each model swap. Judges drift with the judge model.

A judge that agrees with humans 60 percent of the time is a random number generator with a confident tone.

## 5. Running evals

- Run the full set on every prompt, model or retrieval change. A change that moves one slice and breaks another shows up only in the full run.
- Keep the run output as a file: case id, output, score, latency, tokens, cost. Diff two runs case by case.
- Set a noise floor. On 120 cases, a difference under 0.03 in exact match is usually noise. Repeat the run with temperature 0 and a second sample before claiming a gain.
- Store every run with the prompt version, model id and eval set version in its name.

## 6. Failure slices

Report quality per tag, not only overall. A model at 0.94 overall can be 0.62 on the "multiple currencies" slice. That slice is the next error analysis target.
