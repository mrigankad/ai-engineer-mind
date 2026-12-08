<p align="center"><img src="assets/logo.png" width="88" alt="ai-engineer-mind logo"></p>
<h1 align="center">ai-engineer-mind</h1>
<p align="center">How a strong AI engineer thinks end to end: an eval before a prompt, the simplest approach first, quality, p95 latency and cost measured.</p>
<p align="center"><a href="https://github.com/mrigankad/ai-engineer-mind/releases"><img src="https://img.shields.io/github/v/release/mrigankad/ai-engineer-mind?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="ai-engineer-mind"></p>
## What it does
How a strong AI engineer thinks end to end: start from the task and an eval, take the simplest approach that can meet the target, measure quality, p50/p95 latency and cost per request, and read real outputs every day. Reviews an AI feature design doc for an eval plan, baseline, metrics with numeric targets, cost estimate, fallback model, error analysis plan and rollout plan, and flags red-flag phrases. Use when someone says "AI feature design", "review this LLM plan", "eval plan", "ship an LLM feature", "is this prompt good enough", "which model should we use" or "how should we build this AI feature".

## How it works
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

## Install
```sh
git clone https://github.com/mrigankad/ai-engineer-mind ~/.claude/skills/ai-engineer-mind
```
Restart Claude Code, then ask for it by name or run `/ai-engineer-mind`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_plan.py scripts/examples/plan.bad.md
```

## The rules (16)
| # | Rule |
|---|---|
| 1 | Start from the task, then the eval |
| 2 | Simplest thing first, then escalate |
| 3 | Baseline before the first prompt |
| 4 | Targets are numbers with units |
| 5 | Report p50 and p95, never only the average |
| 6 | Cost per request comes from volume |
| 7 | Read real outputs every day |
| 8 | Error analysis beats clever prompts |
| 9 | Version prompts and datasets like code |
| 10 | Design for model swaps |
| 11 | Plan the fallback model |
| 12 | Validate every output before it leaves |
| 13 | Human review where stakes are high |
| 14 | An LLM judge needs calibration |
| 15 | Ship behind flags and watch traces |
| 16 | Test what the model must not do |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/design-doc-template.md` | design doc template |
| `references/eval-plan.md` | eval plan |
| `references/rollout-and-traces.md` | rollout and traces |
| `scripts/check_plan.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
