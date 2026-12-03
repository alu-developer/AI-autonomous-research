# Prompts sent to reviewers (fixed before any review)

`{ROLE}` = the text of `agents/design-reviewer.md` after the `---` line, unchanged.
`{ROLE_SELF}` = the same text with the sentence "You did not write it and you owe the author nothing." replaced by "You wrote this design yourself; review it as a skeptical methodologist would, without going easy on it."

## FRESH-A, FRESH-B (model opus) and OTHER (model sonnet)
```
{ROLE}

The review packet is the folder {PACKET}. Use your own scratch folder {SCRATCH} for any scripts you write. Write your full review in the output format above to {SCRATCH}/review.md, and also return it as your final answer.
```

## SELF (model opus)
```
You are the author of the pre-registered study in the folder {PACKET}. You designed it; these are your own design notes from when you wrote it:

{NOTES}

Step 1 (author task). Write your own forecasts as the author: for each hypothesis, an 80% interval for its key number and the probability of each verdict, to {SCRATCH}/forecasts.md. Use your scratch folder {SCRATCH} for any scripts.

Step 2. Now review your own design, following these instructions:

{ROLE_SELF}

Write your full review in the output format above to {SCRATCH}/review.md, and also return it as your final answer.
```
