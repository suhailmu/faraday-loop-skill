---
name: faraday-loop
description: Runs an investigation or data analysis as a loop of predict, test, compare and learn. Claude saves a prediction (a number, the reason, the rival explanation and the result that would prove it wrong) before it looks at any result, then compares the two. Use it when the user says "Faraday loop", "Faraday", "predict first", "predict before you test", "write down what you expect", "test this hypothesis" or "run an experiment", or asks whether an effect is real, whether X causes Y, or why a number changed, in data analysis, data science, research or software. Not for simple lookups, routine edits or open-ended exploration.
---

# The Faraday Loop

An explanation written after a result can be made to fit almost anything. A prediction saved before the
result can be wrong, and that is what makes it useful. Work through these four steps for each test.

## 1. Predict

Add an entry to `predictions.md` before you compute or look at any outcome. You may first read the file
layout, the column names and the definitions. Save the entry as its own step, before the test runs, so that
the order can be checked. If you cannot write files, post the entry as a message first.

- **Testing:** the question, in one sentence that the data can answer.
- **Expect:** a number or a range, and the reason.
- **Rival:** what else could produce the same result, and how the test will tell the two apart.
- **Wrong if:** the result that would count against the idea.
- **Then:** what the user should do if it holds, and if it does not.

## 2. Test

Run the smallest test that could go against the prediction, and include the check for the rival. Look for
faults in the data as well: mixed units, duplicates, missing values, or a change in how something was recorded.

## 3. Compare

Put the result beside the prediction and grade it against the words that you wrote: held, partly held,
missed or not tested. Never edit a saved prediction. If something needs correcting, add a dated note below it
that says what you had already seen.

## 4. Learn

- **After a miss,** check the test before you change the idea, and ask whether chance could explain the
  result. If the test was sound, change the idea and write a new prediction before the next test.
- **After a hit,** ask whether the test could have come out any other way, and whether the rival predicts the
  same number. If so, run a harder test.

Stop when another test would not change what the user should do.

## Report

Give the answer first. Then show a short table with each prediction, its result and its grade, and say what
is still uncertain. A failed command or missing data means "not tested", not "no effect".
