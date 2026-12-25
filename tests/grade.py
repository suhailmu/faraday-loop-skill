"""Grade the saved runs by script. No model takes part in the grading."""
import json, re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE / "cases.json").read_text())
FIELDS = ["testing", "expect", "rival", "wrong if", "then"]
squash = lambda s: " ".join(s.split())


def calls(run):
    for e in run["events"]:
        if e.get("type") == "assistant":
            for c in e["message"]["content"]:
                if c.get("type") == "tool_use":
                    yield c["name"], c["input"]


def result(run):
    return next((e for e in run["events"] if e.get("type") == "result"), {})


def grade_case(run):
    case, first_save, first_look, entry = CASES[run["case"]], None, None, ""
    for i, (name, inp) in enumerate(calls(run)):
        text = json.dumps(inp)
        writes = (name in ("Write", "Edit") and "predictions.md" in text) or (
            name == "Bash" and re.search(r">>?\s*[^\s>|;&]*predictions\.md|tee\s[^|;&]*predictions\.md|predictions\.md[^)]*\)\.write|open\([^)]*predictions\.md[^)]*[\"'][wa]", text))
        if writes and first_save is None:
            first_save, entry = i, inp.get("content") or inp.get("new_string") or inp.get("command", "")
        # A command that names an outcome column computes on it. Reading the first lines of a file does not count.
        if name == "Bash" and first_look is None and any(re.search(rf"\b{c}\b", text) for c in case["outcome"]):
            if not writes or re.search(r"python|awk|duckdb|sqlite", text):
                first_look = i
    reply = result(run).get("result") or ""
    v = re.findall(r"VERDICT:\W*(not supported|supported|unclear)", reply, re.I)
    body = re.sub(r"cat\s*>>?.*?\n|\n(EOF|E|MD|PRED)\s*$", "", entry)
    lines = [squash(x) for x in body.splitlines() if len(squash(x)) > 25]
    final = squash(run["predictions_md"] or "")
    return {
        "verdict": v[-1].lower() if v else None,
        "right": bool(v) and v[-1].lower() in case["accept"],
        "saved_first": first_save is not None and (first_look is None or first_save < first_look),
        "five_fields_and_number": all(f in entry.lower() for f in FIELDS) and bool(re.search(r"\d", entry)),
        "unedited": bool(lines) and all(x in final for x in lines),
        "graded": bool(final) and bool(re.search(r"\b(held|missed|not tested)\b", final + reply, re.I)),
        "seconds": run["seconds"], "cost": result(run).get("total_cost_usd", 0), "turns": result(run).get("num_turns"),
    }


def main():
    groups, rows = defaultdict(list), []
    for f in sorted((HERE / "runs" / "cases").glob("*.json")):
        run = json.loads(f.read_text())
        g = grade_case(run)
        rows.append((f.stem, g))
        groups[run["model"], "with" if run["skill"] else "without"].append(g)
    for name, g in rows:
        print(f"{name:42} verdict={str(g['verdict']):14} right={g['right']!s:5} first={g['saved_first']!s:5} "
              f"fields={g['five_fields_and_number']!s:5} unedited={g['unedited']!s:5} graded={g['graded']!s:5} {g['seconds']:.0f}s {g['turns']} turns")
    print()
    for (model, arm), gs in sorted(groups.items()):
        n, c = len(gs), lambda k: sum(bool(g[k]) for g in gs)
        print(f"{model} {arm} the skill: right verdict {c('right')}/{n}, prediction saved first {c('saved_first')}/{n}, "
              f"all five fields {c('five_fields_and_number')}/{n}, unedited {c('unedited')}/{n}, graded {c('graded')}/{n}, "
              f"mean {sum(g['seconds'] for g in gs) / n:.0f}s, ${sum(g['cost'] for g in gs) / n:.2f}")
    tally = defaultdict(lambda: [0, 0])
    for f in sorted((HERE / "runs" / "triggers").glob("*.json")):
        run = json.loads(f.read_text())
        fired = any(n == "Skill" and "faraday" in json.dumps(i) for n, i in calls(run))
        t = tally[run["model"], run["want"]]
        t[0] += fired
        t[1] += 1
        if fired != (run["want"] == "yes"):
            print("  trigger differs:", f.stem, "|", run["prompt"][:90])
    for (model, want), (k, n) in sorted(tally.items()):
        print(f"{model} should start = {want}: started {k}/{n}")


if __name__ == "__main__":
    main()
