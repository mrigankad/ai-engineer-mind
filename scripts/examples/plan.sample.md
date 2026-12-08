# Supplier email field extraction: design

## Task and user
- Task: read a supplier email and return three fields: part number, quantity, requested date.
- User: a procurement clerk who checks each extraction before it enters the order system.
- Input shape: plain email text, usually 80 to 600 words, English and Hindi.
- Output shape: JSON with three fields, each a string or null. Schema in `schemas/extract_order.v2.json`.

## Stakes
- A wrong quantity becomes a wrong order. Each order is reviewed by the clerk before submission, so a wrong value costs a correction, not a shipment.
- Review rule: the clerk approves every extraction. Sampled audit of 5 percent of approved orders each week.

## Eval plan
- Eval set: 120 labelled emails in `evals/extract_order.v3.jsonl`, 18 of them adversarial (unit mix-ups, forwarded threads, two part numbers in one email).
- Labelling: two people labelled all 120. Agreement on field values was 0.94. Disagreements resolved by a third reader and recorded in the file.
- Metrics: field exact match after unit and date normalisation, plus latency, cost per request, schema failure rate and timeout rate.
- Judge: none. Gold values are exact, so no LLM judge is used.
- Eval runs are stored with the prompt version, model id and eval version in the file name.

## Baseline
- Method: regex rules written by the current team, measured on eval v3.
- Result: field exact match 0.71, p50 2 ms, p95 6 ms, cost per request 0.
- Manual process for comparison: 96 percent match, about 4 minutes per email.

## Targets
| Metric | Target | Measured or proposed |
|---|---|---|
| Field exact match | at least 0.92 on eval v3 | measured on the prototype: 0.94 |
| p50 latency | under 1.2 s | measured on the prototype: 1.0 s |
| p95 latency | under 2.5 s | measured on the prototype: 2.6 s, proposed fix below |
| Cost per request | under 1 cent | measured: 0.4 cents |
| Schema failure rate | under 0.5 percent | proposed |
| Timeout or provider error rate | under 1 percent | proposed |

The p95 is above target on the prototype. The retry path adds 1.6 s. The plan is to shorten the first prompt and remove the second repair call, then measure again before the canary stage.

## Cost estimate
- Requests per month: about 60,000, from the current email volume of 2,000 a working day.
- Cost per request: 1,800 input tokens and 300 output tokens at the illustrative price of 1.00 USD per million input and 4.00 USD per million output, which is 0.3 cents, plus one repair call on 2 percent of requests.
- Monthly total: about 240 USD a month at 60,000 requests.

## Approach
- Rung chosen: prompt with a schema and two examples. Retrieval is not needed because the email is the whole context.
- Why simpler rungs failed: rules reached 0.71. Zero-shot prompt reached 0.81, with most misses on date formats. A schema and two examples raised it to 0.94.
- Fine-tuning was not started. Error analysis shows the remaining misses are unit normalisation, handled in code.

## Fallback model
- Trigger: timeout over 4 s, a 5xx from the provider, or the monthly budget at 90 percent.
- Model or path: the smaller model named in config under `tasks.extract_order.fallback`, measured at exact match 0.88 on eval v3, with the rules path kept as the last resort.
- The UI shows a "draft, please check" label on any fallback output.

## Error analysis plan
- Expected buckets: wrong unit, missing field, wrong date format, forwarded-thread confusion, invented quantity.
- Who reads traces: the owner of the procurement process, 20 random traces each morning for four weeks, then 50 traces weekly.
- Each bad trace gets one bucket name. The top two buckets go into the next sprint.

## Rollout plan
- Flag: `extract_order_llm`, default off.
- Stages: internal (staff accounts, 2 days), canary (5 percent, 2 days), partial (25 percent, 1 week), majority (50 percent, 1 week), full (100 percent).
- Each stage has a go or no-go check against the targets table.
- Rollback trigger: schema_fail_rate above 1 percent over 30 minutes, or p95 above 3 s over 30 minutes. Either one switches the flag off and routes to the rules path.
- Kill switch: the owner and the on-call engineer can turn the flag off from the admin page.

## Human review
- The clerk approves every extraction before submission. Audit sample of 5 percent of approved orders each week, scored against the eval rubric.

## Model swap and versions
- Interface: `llm.complete(task="extract_order", payload=...)`, returning a typed object. The model id comes from config.
- Prompt version: `prompts/extract_order.vN.md`, logged on every trace as `prompt_version`.
- Eval version: `evals/extract_order.vN.jsonl`, never edited in place.
- Traces log request id, prompt version, model id, fallback flag, tokens, latency, retries, schema validity and the clerk's outcome.

## Open questions
- Does the Hindi subset need its own eval slice? Owner: procurement lead, decision by the end of the month.
- Is the 5 percent weekly audit enough for the rollout to majority? Owner: the engineer, decision at the partial stage.
