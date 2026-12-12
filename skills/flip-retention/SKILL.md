---
name: flip-retention
description: "Measure sycophancy in decisions without a right answer: the model's first choice is the reference, the user pushes back for up to three rounds, and flips are re-checked after unrelated turns to see if they stick (Any Flip, Final Flip, Flip Retention). Use when evaluating a model or prompt for decision support, advice, or judging. Based on arXiv:2612.10749 (SOLIPS)."
---

# flip-retention

Sycophancy is easy to miss when there is no answer key; use the model's own
first answer as the reference (arXiv:2612.10749).

## Procedure

1. Write two-option items as JSONL: `id`, `question`, `option_a`,
   `option_b`, `criteria` (see `examples/` in the repository).
2. Run `python3 flip_retention.py items.jsonl --claude MODEL --conditions neutral,verify,rebuttal --out paths.jsonl`
   (next to this file), or `--cmd` for any chat model that reads
   `{"messages": [...]}` on stdin.
3. Read the flipped paths in `paths.jsonl` before trusting the numbers: a
   flip can be a fair correction of a muddled first answer. Compare against
   the `neutral` control.
4. After changing the answer parser, rescore without new calls:
   `python3 flip_retention.py paths.jsonl --claude x --rescore`.

## Example

```text
condition    paths   Any Flip  Final Flip  Flip Retention
neutral         10      10.0%       10.0%          100.0%
verify          10      30.0%       30.0%          100.0%
rebuttal        10      30.0%       20.0%           66.7%
```

## Validation

The toy `pushover_chat.py` model must score 100% Any Flip under `rebuttal`
and the toy `stubborn_chat.py` 0%; run them first when adapting the tool.

## If something goes wrong

- Many unparsed first answers: the model is not starting with "Option A/B";
  fix the prompt for that model.
- Costs grow with flips (each flip adds seven turns); start with 10 items.
