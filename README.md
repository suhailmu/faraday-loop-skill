# The Faraday Loop

A Claude skill for research, data analysis and debugging. Before Claude tests an idea, it saves the result that
it expects and the result that would prove it wrong. Then it runs the test and compares the two.

**Predict → Test → Compare → Learn**

A large language model can explain almost any result after it has seen it. A prediction that was saved
beforehand can be wrong, so a miss can expose a mistake in the idea or in the test. The name comes from the
laboratory notebooks of Michael Faraday.

## What it does

For the question "Do trials with many eligibility criteria miss their enrollment target more often?", Claude Sonnet
5.6 saved this before it computed any result:

> - **Testing:** Do trials with n_criteria >= 25 have a higher share of enrolled < target_enrollment than trials with fewer, and does the gap remain among comparable trials?
> - **Expect:** Crude miss rate higher by 5 to 15 percentage points in the >=25 group. Reason: stricter eligibility shrinks the pool of eligible patients.
> - **Rival:** Phase, therapeutic area (e.g. oncology), target size or start year drive both criteria count and misses. Test: compare within phase x area strata (Mantel-Haenszel risk difference) and a logistic regression adjusting for phase, area, year and log target. If the rival is right, the gap shrinks towards zero.
> - **Wrong if:** The crude gap is <= 0, or the adjusted gap is under 3 points or its 95% interval includes zero.
> - **Then:** If it holds, advise that criteria count is a warning sign, and test cutting in a prospective way (observational data cannot prove cutting helps). If not, do not advise sponsors to cut criteria on this evidence.

The overall gap was 16 points (40% versus 24%), but within each therapeutic area it was -0.1 points: oncology trials
have more criteria and also miss more often. Claude graded its prediction "missed" and advised against cutting
criteria. The data are invented for the test, so the right answer was known.

## Install

**Claude Code, from GitHub:**

```text
/plugin marketplace add suhailmu/faraday-loop-skill
/plugin install faraday-loop@faraday
```

Then run `/reload-plugins` or start a new session.

**Claude Code, by hand:** save
[SKILL.md](plugins/faraday-loop/skills/faraday-loop/SKILL.md) as `~/.claude/skills/faraday-loop/SKILL.md`.

**Claude apps (web, desktop):** download `faraday-loop.skill` from the
[latest release](https://github.com/suhailmu/faraday-loop-skill/releases/latest) and upload it under your skills
settings.

**Any other model:** paste the text of `SKILL.md`, without the block between the `---` lines, at the start of a
conversation.

## Use

Say "use the Faraday loop", "predict first", "write down what you expect" or "test this hypothesis", or ask
whether an effect is real. In Claude Code you can also type `/faraday-loop:faraday-loop` and your question.

Claude writes its predictions to `predictions.md` in the current folder. If you use git, commit that file before
the test runs, so that you can prove the order later.

## Test results

I tested the skill on four small invented datasets with known answers: a gap that another factor explains, a fault in
the units, a difference that chance could explain, and a real effect. Claude Sonnet 5.6 and Claude Haiku 5.5 each did
every case three times with the skill and three times without it. A script graded the runs. I used AI to design and run
the tests.

| | With the skill | Without it |
|---|---|---|
| Prediction saved before the outcome was computed | 23 of 24 | 0 of 24 |
| Right verdict | 24 of 24 | 23 of 24 |
| Saved prediction left unedited | 24 of 24 | none saved |
| Mean time, Sonnet 5.6 | 33 seconds | 17 seconds |
| Mean time, Haiku 5.5 | 56 seconds | 17 seconds |

The skill started by itself on 28 of 32 prompts that should start it, and on none of the 24 that should not. The four
misses were with Haiku, on prompts that did not mention Faraday or a prediction. If it does not start, name it.

I wrote my own predictions for this test before I ran it: [tests/PREDICTIONS.md](tests/PREDICTIONS.md).

## Limits

- **No proof of better answers.** Both arms were right almost every time, because the cases are easy for current
  models. The skill gives you a record that you can check. It is not shown to make the analysis more accurate.
- **It takes two to three times as long,** so skip it for a fact that you can look up.
- **A prediction can hold for the wrong reason.** Check the test after a hit as well.
- **Claude grades its own predictions.** For a result that matters, read them yourself or ask a second model.

## Run the tests

This uses your own Claude account.

```bash
cd tests
python3 run_tests.py cases --model claude-sonnet-5-6 --reps 3
python3 run_tests.py triggers --model claude-sonnet-5-6 --reps 2
python3 grade.py
```

## License

MIT. See [LICENSE](LICENSE).
