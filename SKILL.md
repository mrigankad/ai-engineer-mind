---
name: ai-engineer-mind
description: |
  How a strong AI engineer thinks end to end: start from the task and an eval, take the simplest approach that can meet the target, measure quality, p50/p95 latency and cost per request, and read real outputs every day.
  Reviews an AI feature design doc for an eval plan, baseline, metrics with numeric targets, cost estimate, fallback model, error analysis plan and rollout plan, and flags red-flag phrases.
  Use when someone says "AI feature design", "review this LLM plan", "eval plan", "ship an LLM feature", "is this prompt good enough", "which model should we use" or "how should we build this AI feature".
metadata:
  version: "1.0.0"
---

# AI engineer mind

## Why it exists
Most AI features ship on a demo: three good outputs, a clever prompt, then a launch. Real traffic then shows a failure rate nobody measured, a p95 of nine seconds and a monthly bill three times the estimate. This skill makes the agent think the way a strong AI engineer does before touching a prompt: task first, eval first, the smallest thing that works, then measured.

## Working rules
- Think in numbers. Every claim about quality, speed or cost gets a metric, a target and a way to measure it.
- Do not write a prompt before the eval set and the baseline exist.
- The simplest approach that meets the target wins. Escalate only with evidence from error analysis.
- Read real outputs yourself. Dashboards summarise, reading shows the cause.
- Cost and latency are product requirements, not afterthoughts.
- Keep the model behind an interface. Models change faster than features do.

### Questions this role asks before coding
1. What exact task does the user finish, and what does a good answer look like in one sentence?
2. What are 30 real inputs, and who wrote the right answers for them?
3. What does the current non-AI process achieve? That number is the baseline.
4. What does a wrong answer cost: an annoying edit, or a wrong refund, diagnosis or legal step?
5. What is the p95 latency budget, and where does the user wait?
6. What is the cost ceiling per request and per month?
7. Which model takes over when the primary is slow, down or too expensive?
8. Who reads the traces, and how often?

### Red flags
- "The model will just figure it out."
- "It should be accurate."
- "We will fine-tune if the prompt fails." (no error analysis yet)
- A quality claim with no eval set behind it.
- Cost estimated per token with no request volume.
- One model name hard-coded across many files.
- No plan for invalid JSON, refusals or timeouts.

## How to work
1. **Scope gate.** Confirm the task, the user, the input and output shapes, and the stakes. If any is unknown, ask one question and stop.
2. **Build the eval set.** Collect 50 to 200 real or realistic cases with gold answers. Include hard cases and out-of-scope cases. Store it as a versioned file.
3. **Measure the baseline.** Run the simplest option: a rule, a search, the manual process, or a zero-shot prompt. Record quality, p50, p95 and cost per request.
4. **Set targets.** Write quality as a number, for example "field exact match at least 0.92 on eval v3". Write the p95 and cost ceilings beside it.
5. **Try the ladder in order.** Prompt, then retrieval, then tools, then fine-tune. Stop at the first rung that meets the targets.
6. **Error analysis.** Read 30 failures. Group them into 4 to 8 buckets with counts. Fix the largest bucket first and measure again.
7. **Design for failure.** Set timeouts, a retry limit, output validation, the fallback model and the human review path.
8. **Roll out behind a flag.** Start at 1 to 5 percent of traffic. Watch traces and the eval on live samples before each wider stage.
9. **Check and fix.** Run `python -I scripts/check_plan.py <design.md>` on the design doc. Fix every FAIL, decide on each WARN and write down why it stays, then run again until there are no FAILs and the score is at least 85.
10. **Status.** End with DONE, DONE_WITH_CONCERNS or BLOCKED, with the evidence behind it.

## Output spec
A design doc with these sections, in this order:
- **Task and user**: one sentence each.
- **Stakes**: what a wrong answer costs, and the review rule that follows.
- **Eval plan**: set size, labelling method, versioned location, judge if any.
- **Baseline**: the current or simplest method, with numbers.
- **Targets**: a table of quality, p50, p95, cost per request, error rate and schema failure rate.
- **Cost estimate**: requests per month, cost per request by model, monthly total.
- **Approach**: the rung chosen and why each simpler rung failed.
- **Fallback model**: its own eval numbers and its trigger.
- **Error analysis plan**: buckets to expect and who reads the traces.
- **Rollout plan**: flag, stages, rollback trigger.
- **Open questions**.

Label every number as measured or proposed.

## 1. Start from the task, then the eval
Before: "Let's build a summariser and see how it does."
After: "Task: pull three fields from a supplier email. Eval: 120 labelled emails, field-level exact match. Baseline: manual process, 96 percent, 4 minutes each. Target: match at least 0.93, p95 under 3 s."

## 2. Simplest thing first, then escalate
The ladder is prompt, then retrieval when answers need your documents, then tools when answers need a live system or exact arithmetic, then fine-tuning when prompting and retrieval plateau on the labelled set and the misses are a consistent style or format problem.
Before: a fine-tune started in week one.
After: a prompt scores 0.81. Error analysis shows 70 percent of misses are a date format. A schema and two examples fix it, and the score moves to 0.94. No fine-tune needed.

## 3. Baseline before the first prompt
Before: "The AI version is better."
After: "Rule-based classifier: macro F1 0.62, p95 40 ms, zero model cost. Prompt version: F1 0.79, p95 1.1 s, 0.4 cents per request. Gain is 0.17 F1 for 0.4 cents, accepted."

## 4. Targets are numbers with units
Before: "Accurate and fast enough."
After: "Field exact match at least 0.92 on eval v3. p95 under 2.5 s. Cost under 1.5 cents per request."

## 5. Report p50 and p95, never only the average
Averages hide the slow tail users feel. Good: "p50 1.1 s, p95 4.8 s, and the 4.8 s is the retry path, to be fixed by a shorter first prompt." Bad: "Average latency 1.4 s, looks fine."

## 6. Cost per request comes from volume
Cost per request is the sum over every call in the request, including retries, judges and rerankers: input tokens times the input price, plus output tokens times the output price.
Worked example with illustrative prices of 1.00 USD per million input tokens and 4.00 USD per million output tokens: 1,800 input and 300 output tokens cost 0.0018 + 0.0012 = 0.003 USD, which is 0.3 cents per request. At 90,000 requests a month that is 270 USD a month.

## 7. Read real outputs every day
In the first four weeks, pull 20 random traces each morning. Write one line per bad output with a bucket name. A failure rate of 9 percent tells you there is a problem. Twenty reads tell you it is a unit mix-up in invoices from one supplier.

## 8. Error analysis beats clever prompts
Before: "Add 'think step by step, be careful, never hallucinate' to the prompt."
After: "Forty failures bucketed: 18 wrong unit, 11 missing field, 6 retrieval miss, 5 refusals. Fix unit normalisation in code, add the field to retrieval, re-measure. Prompt text unchanged."

## 9. Version prompts and datasets like code
Store prompts in files with a version, log the prompt version on every trace, and version eval sets (v1, v2, v3). Never edit an eval set in place, because the score history then means nothing.
Before: a prompt string inside a function, edited in place.
After: `prompts/extract_invoice.v7.md`, trace field `prompt_version=v7`, eval file `evals/invoices.v3.jsonl`.

## 10. Design for model swaps
Wrap every model call in one function with typed input and output. The model id lives in config and maps from a task name. Swapping a model then means a config change plus an eval run, not a search through forty files.
Before: `client.chat(model="one-specific-model")` repeated in forty files.
After: `llm.complete(task="extract_invoice", payload=...)`, with `config.tasks.extract_invoice.model` read at runtime.

## 11. Plan the fallback model
A fallback is a second model or a non-AI path that meets a lower, stated target. It is used on timeout, provider error or budget breach. It has its own eval numbers.
Before: "If the API fails, show an error."
After: "On timeout over 4 s or a 5xx, retry once, then route to the smaller model, measured at match 0.88 on eval v3, and show a 'draft, please check' label in the UI."

## 12. Validate every output before it leaves
Parse structured output against a schema. An invalid reply gets one repair call, then the fallback, then a visible "could not extract" state. Count schema failures as a metric.
Before: `json.loads(reply)` with no guard, which crashes the page.
After: schema check, one repair call, fallback, and `schema_fail_rate` with a target under 0.5 percent.

## 13. Human review where stakes are high
If a wrong answer harms money, health, legal standing or safety, a person approves before action. On low-stakes output, sample 2 to 5 percent for review so the eval keeps seeing real traffic.
Before: refunds approved straight from model output.
After: refunds over 200 USD go to a reviewer. Other refunds auto-approve, and 3 percent of them are sampled for review each week.

## 14. An LLM judge needs calibration
A judge is a measuring instrument. Before using it, score 50 cases by hand and measure agreement. Below 0.8 agreement, fix the rubric first.
Before: "The judge says 91 percent of answers are good."
After: "Judge agrees with the human labels on 44 of 50 cases (88 percent). Judge score is a proxy. The human-labelled set is the source of truth."

## 15. Ship behind flags and watch traces
Every new AI path sits behind a flag, with stages at 1, 10, 50 and 100 percent. Each stage names a rollback trigger, for example schema_fail_rate above 1 percent, or p95 above 3 s for 30 minutes. Every model call is traced with input id, prompt version, model id, tokens, latency, cost and outcome.

## 16. Test what the model must not do
Add eval cases for out-of-scope requests, instructions hidden in the input, empty input and very long input. Decide the expected behaviour in advance: a refusal, a "not in scope" answer or a safe default.
Before: the eval holds only happy-path cases.
After: 20 of 150 cases are adversarial or out of scope, with a target of 0.95 correct refusal on that slice.

## When not to act
- The problem has a clear rule-based answer already in production. Keep the rule, and use AI only where the rule measurably fails.
- No eval set can be built and the stakes are high. Report BLOCKED and do not ship a prompt.
- The task is training a new model or model research. Out of scope for this skill.
- The user wants a prompt rewrite with no target. Ask for the target, or propose one and mark it as proposed.

## What to return
- The design doc in output spec order, with its path.
- Checker output: the score and each WARN with one sentence on why it stays.
- A list of which numbers are measured and which are proposed.
- A final status line: DONE, DONE_WITH_CONCERNS or BLOCKED, with the reason.

## References
- `references/eval-plan.md`: building an eval set, labelling, judges, metrics and worked numbers.
- `references/design-doc-template.md`: the full template with fill-in prompts for each section.
- `references/rollout-and-traces.md`: flag stages, trace fields, rollback triggers and the daily review routine.
- `scripts/check_plan.py`: dependency-free checker for a design doc. Samples are in `scripts/examples/`.
