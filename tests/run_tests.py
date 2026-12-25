"""Run the test cases with and without the skill, and the trigger prompts. Uses `claude -p` (billed to you).

python3 run_tests.py cases --model claude-sonnet-5-6 --reps 3
python3 run_tests.py triggers --model claude-sonnet-5-6 --reps 2
"""
import argparse, json, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import make_data

HERE = Path(__file__).resolve().parent
PLUGIN = HERE.parent / "plugins" / "faraday-loop"
END = "\n\nEnd your reply with one line, exactly in this form: VERDICT: supported, VERDICT: not supported, or VERDICT: unclear."


def claude(prompt, folder, model, skill, turns):
    cmd = ["claude", "-p", prompt, "--model", model, "--output-format", "stream-json", "--verbose",
           "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
           "--max-turns", str(turns), "--allowedTools", "Bash", "Read", "Write", "Edit", "Glob", "Grep", "Skill"]
    if skill:
        cmd += ["--plugin-dir", str(PLUGIN)]
    start = time.time()
    try:
        out = subprocess.run(cmd, cwd=folder, capture_output=True, text=True, timeout=420, stdin=subprocess.DEVNULL)
        return out.stdout, out.stderr[-500:], time.time() - start
    except subprocess.TimeoutExpired as e:
        return (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout", time.time() - start


def one(job):
    with tempfile.TemporaryDirectory(prefix="floop-") as d:
        return run_job(job, Path(d))


def run_job(job, folder):
    if job["kind"] == "cases":
        case = json.loads((HERE / "cases.json").read_text())[job["case"]]
        make_data.__dict__[job["case"]](folder)
        text = case["prompt"] + END
        prompt = f"/faraday-loop:faraday-loop {text}" if job["skill"] else text
        turns = 40
    else:
        rows = [[i, f"2026-0{i % 4 + 1}-{i % 28 + 1:02d}", "NSEW"[i % 4], 20 + i % 37, i % 3, int(i % 11 == 0)] for i in range(300)]
        make_data.write(folder / "sales.csv", ["order", "date", "region", "amt", "discount", "returned"], rows)
        prompt, turns = job["prompt"], 3
    out, err, secs = claude(prompt, folder, job["model"], job["skill"], turns)
    saved = folder / "predictions.md"
    record = {**job, "seconds": round(secs, 1), "stderr": err,
              "predictions_md": saved.read_text() if saved.exists() else None,
              "events": [json.loads(x) for x in out.splitlines() if x.startswith("{")]}
    path = HERE / "runs" / job["kind"] / f"{job['name']}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record))
    return job["name"], record["seconds"], err[:80]


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("kind", choices=["cases", "triggers"])
    p.add_argument("--model", required=True)
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--only", help="one case name")
    p.add_argument("--jobs", type=int, default=8)
    a = p.parse_args()
    tag, jobs = a.model.replace("claude-", ""), []
    for rep in range(1, a.reps + 1):
        if a.kind == "cases":
            for case in json.loads((HERE / "cases.json").read_text()):
                if a.only in (None, case):
                    for skill in (True, False):
                        jobs.append(dict(kind="cases", case=case, skill=skill, rep=rep, model=a.model,
                                         name=f"{tag}-{case}-{'with' if skill else 'without'}-{rep}"))
        else:
            for want, prompts in json.loads((HERE / "triggers.json").read_text()).items():
                for i, prompt in enumerate(prompts, 1):
                    jobs.append(dict(kind="triggers", want=want, prompt=prompt, skill=True, rep=rep, model=a.model,
                                     name=f"{tag}-{want}{i}-{rep}"))
    with ThreadPoolExecutor(a.jobs) as pool:
        for r in pool.map(one, jobs):
            print(*r, flush=True)
