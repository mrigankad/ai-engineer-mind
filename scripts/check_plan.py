#!/usr/bin/env python3
"""Review an AI feature design doc (markdown) against the checklist a strong
AI engineer applies: eval plan, baseline, numeric targets, p50 and p95
latency, cost per request, monthly cost, fallback model, error analysis,
rollout and rollback, human review, model swap, versions, traces, schema
validation, and red-flag phrases.

Usage:
    python check_plan.py design.md

Exit code is always 0. The report prints OK, WARN and FAIL lines, then a
score out of 100. Score: OK counts 1, WARN counts 0.5, FAIL counts 0,
divided by all checks.
"""
import argparse
import re
import sys

NUM = r"\d+(?:\.\d+)?"
# A target is a bound (operator form), not a measured value such as "p95 6 ms".
BOUND = re.compile(
    r"(>=|<=|>|<|under|below|above|over|at least|at most|within|no more than)\s*\$?" + NUM,
    re.IGNORECASE,
)
MONEY = re.compile(r"\$\s*\d|\d\s*(?:cents?|usd|dollars?)\b|\d\s*\$", re.IGNORECASE)
QUALITY = re.compile(
    r"\b(accuracy|precision|recall|f1|exact match|match rate|faithful\w*|pass rate|"
    r"quality|correct\w*|groundedness|agreement|match)\b",
    re.IGNORECASE,
)
COST_PER_REQ = re.compile(r"cost (?:per|/) (?:request|call|query|1k|1,000|1000|thousand)|per request", re.IGNORECASE)
MONTHLY = re.compile(r"per month|a month|monthly|/month", re.IGNORECASE)
EVAL_SIZE = re.compile(
    r"\b(\d+)\s+(?:labell?ed|gold|cases|examples|questions|items|samples|inputs|tickets|emails|documents|rows)\b",
    re.IGNORECASE,
)

# (label, pattern, missing level) for presence checks. Missing level: FAIL or WARN.
PRESENCE = [
    ("eval plan", r"\beval(?:uation)?s?\b", "FAIL"),
    ("baseline", r"\bbaseline\b", "FAIL"),
    ("fallback model", r"\bfallback\b", "FAIL"),
    ("error analysis plan", r"error analysis", "FAIL"),
    ("rollout plan", r"\brollout\b|\broll out\b|\bcanary\b|\bstages?\b", "FAIL"),
    ("rollback trigger", r"\brollback\b|\broll back\b|kill switch", "WARN"),
    ("feature flag", r"\bflags?\b", "WARN"),
    ("human review", r"human review|human-in-the-loop|human in the loop|reviewer|manual review", "WARN"),
    ("model swap design", r"\bswap\w*|model-agnostic|provider-agnostic|adapter|behind an interface|config(?:uration)? (?:file|key)", "WARN"),
    ("versioned prompts and datasets", r"\bversion\w*|\bv\d+\b", "WARN"),
    ("traces", r"\btraces?\b|tracing", "WARN"),
    ("schema validation", r"\bschema\b|\bjson\b|\bvalidat\w*", "WARN"),
]

RED_FLAGS = [
    (r"the model will just", "WARN", "assumes behaviour nobody tested"),
    (r"should be accurate", "WARN", "quality claim without a number"),
    (r"should just work", "WARN", "no test behind the claim"),
    (r"just prompt", "WARN", "prompt-first without a baseline"),
    (r"will never hallucinate", "FAIL", "no model guarantees this"),
    (r"100\s*(?:%|percent)\s*accurate", "FAIL", "no eval can show this"),
]


def lines_matching(lines, pattern, flags=re.IGNORECASE):
    rx = re.compile(pattern, flags)
    return [(i + 1, ln) for i, ln in enumerate(lines) if rx.search(ln)]


def run(text):
    lines = text.splitlines()
    results = []

    def add(level, label, detail):
        results.append((level, label, detail))

    if not text.strip():
        add("FAIL", "document", "design doc is empty")
        return results

    # Presence checks
    for label, pattern, missing in PRESENCE:
        hits = re.findall(pattern, text, re.IGNORECASE)
        if label == "eval plan":
            ok = len(hits) >= 2
            if ok:
                add("OK", label, f"{len(hits)} mentions")
            else:
                add("FAIL", label, "mention an eval set, its size and where it lives (need 2 or more mentions)")
            continue
        if hits:
            add("OK", label, f"{len(hits)} mention(s)")
        else:
            add(missing, label, "missing from the doc")

    # Quality target as a number
    quality_target = [ln for _, ln in lines_matching(lines, QUALITY.pattern) if BOUND.search(ln)]
    if quality_target:
        add("OK", "quality target with a number", quality_target[0].strip()[:90])
    else:
        add("FAIL", "quality target with a number", "no quality metric has a numeric target, for example 'at least 0.92'")

    # p50 and p95 with targets
    for pct in ("p50", "p95"):
        hits = [ln for _, ln in lines_matching(lines, rf"\b{pct}\b") if BOUND.search(ln)]
        if hits:
            add("OK", f"{pct} latency target", hits[0].strip()[:90])
        else:
            add("FAIL" if pct == "p95" else "WARN", f"{pct} latency target",
                f"no {pct} line with a number and unit (for example 'under 2.5 s')")

    # Cost per request
    cost_lines = [ln for _, ln in lines_matching(lines, COST_PER_REQ.pattern) if MONEY.search(ln)]
    if cost_lines:
        add("OK", "cost per request", cost_lines[0].strip()[:90])
    elif lines_matching(lines, COST_PER_REQ.pattern):
        add("WARN", "cost per request", "cost per request named but without an amount")
    else:
        add("FAIL", "cost per request", "no cost per request with an amount (cents or USD)")

    monthly = [ln for _, ln in lines_matching(lines, MONTHLY.pattern) if MONEY.search(ln)]
    if monthly:
        add("OK", "monthly cost", monthly[0].strip()[:90])
    else:
        add("WARN", "monthly cost", "no monthly total; multiply cost per request by requests per month")

    # Eval set size
    sizes = [int(m.group(1)) for m in EVAL_SIZE.finditer(text)]
    if sizes and max(sizes) >= 50:
        add("OK", "eval set size", f"{max(sizes)} cases named")
    elif sizes:
        add("WARN", "eval set size", f"largest named set is {max(sizes)} cases, aim for 50 or more")
    else:
        add("WARN", "eval set size", "no case count named for the eval set")

    # Red flags
    flagged = 0
    for pattern, level, why in RED_FLAGS:
        for lineno, ln in lines_matching(lines, pattern):
            flagged += 1
            add(level, f"red flag line {lineno}", f"'{pattern}' ({why})")
    if flagged == 0:
        add("OK", "red-flag phrases", "none found")

    return results


def score_of(results):
    total = len(results)
    if total == 0:
        return 0
    points = sum({"OK": 1.0, "WARN": 0.5, "FAIL": 0.0}[lvl] for lvl, _, _ in results)
    return round(100 * points / total)


def main():
    parser = argparse.ArgumentParser(description="Check an AI feature design doc against the engineer checklist.")
    parser.add_argument("path", help="path to the design doc (markdown)")
    args = parser.parse_args()

    try:
        with open(args.path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError as exc:
        print(f"FAIL file: cannot read {args.path} ({exc})")
        print("Score: 0/100")
        return 0

    results = run(text)
    for level, label, detail in results:
        print(f"{level:<5} {label}: {detail}")

    score = score_of(results)
    fails = sum(1 for lvl, _, _ in results if lvl == "FAIL")
    warns = sum(1 for lvl, _, _ in results if lvl == "WARN")
    print(f"Summary: {fails} FAIL, {warns} WARN, {len(results) - fails - warns} OK")
    print(f"Score: {score}/100")
    print("Status: " + ("ready for review" if fails == 0 and score >= 85 else "not ready, fix FAIL lines first"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
