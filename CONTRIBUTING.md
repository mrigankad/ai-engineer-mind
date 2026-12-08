# Contributing

## Adding a red-flag phrase
1. Write the phrase as a case-insensitive regex in `RED_FLAGS` in `scripts/check_plan.py`, with a level (WARN or FAIL) and a short reason.
2. Add a line containing the phrase to `scripts/examples/plan.bad.md`.
3. Run the checker on both samples. The sample must still score 100 and the bad one must still score under 50.

## Adding a presence check
Add a row to `PRESENCE` with a label, a regex and the level used when it is missing. Keep the regex to words a design doc would really use.

## Testing
```sh
python -I scripts/check_plan.py scripts/examples/plan.sample.md
python -I scripts/check_plan.py scripts/examples/plan.bad.md
```

## Style
Plain words, no em or en dashes, no vendor model names in examples. Examples use illustrative prices and made-up numbers, labelled as such.
