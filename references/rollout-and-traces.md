# Rollout and traces

## 1. Flag stages

| Stage | Traffic | Exit check | Minimum time |
|---|---|---|---|
| Internal | staff accounts only | 20 traces read by the team, no bucket above 10 percent | 2 days |
| Canary | 1 to 5 percent | schema failure rate under target, p95 under target | 2 days |
| Partial | 10 to 25 percent | eval on live samples matches offline eval within 0.03 | 1 week |
| Majority | 50 percent | cost per request within 10 percent of estimate | 1 week |
| Full | 100 percent | rollback path tested once in staging | none |

Keep the old path behind the same flag for two weeks after full rollout.

## 2. Rollback triggers

Write each trigger as metric, threshold, window. Examples:

- `schema_fail_rate > 1 percent` over 30 minutes: flip the flag off.
- `p95 latency > 3 s` over 30 minutes: route to fallback.
- `cost per hour > 1.5x forecast` over 2 hours: route to fallback and page the owner.
- `user thumbs-down rate > 8 percent` over one day: stop the stage and read 50 traces.

A trigger without a window flips on a single bad request. A window without a threshold never flips.

## 3. Trace fields

Log one trace per request with these fields. Missing fields make the error analysis guesswork.

| Field | Example | Why |
|---|---|---|
| request_id | `req_8f2a` | joins to the user event |
| task | `extract_invoice` | groups the traces |
| prompt_version | `v7` | ties a change to a result |
| model_id | `model-small-2026-03` | the model that actually answered |
| fallback_used | `false` | shows how often the fallback runs |
| input_tokens, output_tokens | `1800`, `300` | cost check |
| latency_ms_total, latency_ms_model | `1140`, `980` | separates model time from our time |
| retries | `1` | the hidden tail |
| schema_valid | `true` | schema failure rate |
| outcome | `accepted`, `edited`, `rejected` | the user's verdict |
| cost_usd | `0.0030` | cost per request, summed over calls |

Do not log raw personal data into traces. Log a hash or an internal id, and keep the full input in a restricted store with a retention limit.

## 4. Daily review routine

First four weeks, every working day, 30 minutes:

1. Read 20 random traces, starting with `outcome = rejected` and `schema_valid = false`.
2. Write one line per bad trace with a bucket name.
3. Look at the top two buckets. Is either growing since yesterday?
4. Check the four dashboard numbers: quality proxy, p95, schema failures, cost per request.
5. Write one decision: keep, fix, or roll back. Record it in the rollout log with the date.

After four weeks, move to a weekly review of 50 traces and a monthly eval run on fresh cases.

## 5. Error buckets

Start with these buckets and merge or split them as the reading goes on:

- Wrong value (right field, wrong answer)
- Missing field
- Wrong unit, date or currency format
- Retrieval miss (the right document was not in context)
- Refusal or hedge where an answer existed
- Invented detail (not in the input)
- Format break (schema or markup)
- Timeout or provider error
- Out of scope, handled badly

Count each bucket per day. A bucket that doubles after a release is a regression, even if the overall score holds.
