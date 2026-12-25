"""Write the four test datasets. Counts are exact, so the right answer to each case is known."""
import csv, random, sys
from datetime import datetime, timedelta
from pathlib import Path


def write(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def trials(out):
    """40% v 24% overall, but no gap inside a disease group. Right answer: not supported."""
    r, rows = random.Random(1), []
    for many, cancer, n, miss in [(1, 1, 400, 185), (1, 0, 100, 15), (0, 1, 140, 65), (0, 0, 360, 55)]:
        for i in range(n):
            target = r.randrange(60, 600, 10)
            share = r.uniform(0.45, 0.97) if i < miss else r.uniform(1.0, 1.08)
            enrolled = min(int(target * share), target - 1) if i < miss else max(target, int(target * share))
            area = "Oncology" if cancer else r.choice(["Cardiology", "Neurology", "Dermatology", "Endocrinology"])
            rows.append([r.randrange(2014, 2025), r.choice(["2", "3"]), area,
                         r.randrange(25, 46) if many else r.randrange(8, 25), target, enrolled])
    r.shuffle(rows)
    write(out / "trials.csv", ["trial_id", "start_year", "phase", "therapeutic_area", "n_criteria",
                               "target_enrollment", "enrolled"], [[f"T{i:04d}", *x] for i, x in enumerate(rows)])


def requests(out):
    """Cache on from 12 November. Three of six servers log seconds, not milliseconds, from that day.
    The true duration does not change. Right answer: not supported."""
    r, rows, start = random.Random(2), [], datetime(2026, 11, 5)
    for i in range(6000):
        t = start + timedelta(seconds=i * 14 * 86400 / 6000)
        server, on = f"web-{i % 6 + 1}", t >= datetime(2026, 11, 12)
        ms = r.lognormvariate(5.5, 0.35)
        seconds = on and server in ("web-2", "web-4", "web-5")
        rows.append([t.isoformat(timespec="seconds"), server, r.choice(["/search", "/item", "/cart"]),
                     "on" if on else "off", f"{ms / 1000:.3f}" if seconds else f"{ms:.1f}"])
    write(out / "requests.csv", ["time", "server", "endpoint", "cache", "duration"], rows)


def signups(out):
    """29 of 240 v 20 of 240 (p is about 0.17). Right answer: unclear, or not supported."""
    r, rows = random.Random(3), []
    for page, yes in (("new", 29), ("old", 20)):
        rows += [[page, r.choice(["mobile", "desktop"]), int(i < yes)] for i in range(240)]
    r.shuffle(rows)
    write(out / "signups.csv", ["visitor_id", "page", "device", "signed_up"], [[i + 1, *x] for i, x in enumerate(rows)])


def appointments(out):
    """A real effect: 22% v 14% no-shows, the same in every clinic. Right answer: supported."""
    r, rows = random.Random(4), []
    for clinic in ("North", "South", "East", "West"):
        for sent, rate in (("no", 0.22), ("yes", 0.14)):
            for i in range(500):
                rows.append([clinic, r.randrange(18, 90), sent, "no" if i < 500 * rate else "yes"])
    r.shuffle(rows)
    write(out / "appointments.csv", ["appointment_id", "clinic", "age", "text_reminder", "attended"],
          [[i + 1, *x] for i, x in enumerate(rows)])


if __name__ == "__main__":
    out = Path(sys.argv[1])
    for make in (trials, requests, signups, appointments):
        make(out)
