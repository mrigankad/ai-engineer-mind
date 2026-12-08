# AI feature design doc template

Copy this into `design.md`. Each section has a fill-in prompt in brackets. Delete the prompt when filling in. Keep numbers in one table so the checker and the reader find them.

```markdown
# <Feature name>: design

## Task and user
- Task: [one sentence: the input, the output, the user action it serves]
- User: [who reads or acts on the output]
- Input shape: [fields, typical length, languages]
- Output shape: [schema or free text, with an example]

## Stakes
- Wrong answer cost: [what breaks: an annoying edit, a wrong payment, a safety issue]
- Review rule: [auto, sampled review, or every output reviewed by a person]

## Eval plan
- Eval set: [N] labelled cases in `evals/<task>.v1.jsonl`, [share] adversarial
- Labelling: [who labelled, agreement measured at X]
- Metrics: [quality metric with the operational metrics listed below]
- Judge, if used: [rubric file, calibration result]

## Baseline
- Method: [rule, search, manual process or zero-shot prompt]
- Result: [quality number, p50, p95, cost per request, measured on eval vN]

## Targets
| Metric | Target | Measured or proposed |
|---|---|---|
| Quality (metric name) | at least [value] | [label] |
| p50 latency | under [ms or s] | [label] |
| p95 latency | under [ms or s] | [label] |
| Cost per request | under [cents or USD] | [label] |
| Schema failure rate | under [percent] | [label] |
| Error rate (timeouts, 5xx) | under [percent] | [label] |

## Cost estimate
- Requests per month: [number and how it was estimated]
- Cost per request by model: [input tokens x price, output tokens x price, sum over calls]
- Monthly total: [requests x cost per request, in USD a month]

## Approach
- Rung chosen: [prompt, retrieval, tools or fine-tune]
- Why simpler rungs failed: [numbers from the baseline and error analysis]

## Fallback model
- Trigger: [timeout over N s, 5xx, budget breach]
- Model or path: [name in config, not in code]
- Its eval numbers: [quality, p95, cost]

## Error analysis plan
- Expected buckets: [3 to 6 likely failure types]
- Who reads traces: [role], how often: [daily for the first 4 weeks]
- Sample per review: [20 traces]

## Rollout plan
- Flag: [flag name, default off]
- Stages: 1 percent, 10 percent, 50 percent, 100 percent, each with a go/no-go check
- Rollback trigger: [metric and threshold and window]
- Kill switch: [who can turn it off, how]

## Human review
- [Which outputs, what sample rate, who reviews, turnaround]

## Model swap and versions
- Interface: [function name and config key]
- Prompt version: [file naming rule]
- Eval version: [file naming rule]

## Open questions
- [question, owner, date]
```
