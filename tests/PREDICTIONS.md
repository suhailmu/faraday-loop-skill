# Predictions for the test of this skill

Written on 24 December 2026, before any run. 4 cases, 2 models (Claude Sonnet 5.6 and Claude Haiku 5.5),
3 runs each, with and without the skill: 48 runs, 24 for each arm.

## 1. The skill makes Claude predict first

- **Testing:** whether a run with the skill saves its prediction before it computes on the outcome column.
- **Expect:** at least 22 of 24 runs with the skill, and 0 to 2 of 24 without it, because the instruction is explicit.
- **Rival:** the script could misread the order. I will read at least two transcripts by eye.
- **Wrong if:** fewer than 20 of 24 with the skill.
- **Then:** if it holds, publish. If not, change the wording of step 1 and run all the cases again.

## 2. The skill does not make the answers worse

- **Testing:** whether the verdicts are right as often with the skill as without it.
- **Expect:** 22 to 24 of 24 with the skill, and 20 to 24 without it. These cases are easy for current models,
  so I do not expect to show an improvement.
- **Rival:** a difference of 1 or 2 runs is chance at this size.
- **Wrong if:** the skill gives 3 or more fewer right verdicts than the runs without it.
- **Then:** if it is wrong, do not publish until the cause is known.

## 3. The skill starts on the right requests

- **Testing:** whether 8 prompts that should start the skill do, and 6 that should not do not (2 runs each, 2 models).
- **Expect:** at least 26 of 32 that should, with the misses among prompts that do not name Faraday or a prediction;
  at most 2 of 24 that should not.
- **Wrong if:** fewer than 22 of 32, or more than 4 of 24.
- **Then:** if it is wrong, change the description and run all the prompts again.

## Notes added later

- **24 December 2026, before the main run.** I made two trial runs (Haiku, trials case, with and without the skill)
  to check that the "without" runs load no Faraday skill. They do not. Both verdicts were right. The grading script
  took `ls predictions.md 2>/dev/null` for a save, so I fixed the script. The main run repeats these two runs.
- **24 December 2026, after the main run.** 104 runs, none failed. Graded by `grade.py`; full list in
  [RESULTS.txt](RESULTS.txt).
  1. **Held.** The prediction came first in 23 of 24 runs with the skill, and in 0 of 24 without it. I read three
     transcripts by eye and the order was right in two of them. The third is the exception: Haiku checked the outcome
     column for blank values before it saved the prediction, which the script counts as a failure.
  2. **Held.** Right verdicts: 24 of 24 with the skill, 23 of 24 without it. One run is chance at this size, so this
     does not show that the skill improves the answers.
  3. **Held.** The skill started on 28 of 32 prompts that should start it, and on 0 of 24 that should not. The 4
     misses were all Haiku, on the two prompts that name neither Faraday nor a prediction.
