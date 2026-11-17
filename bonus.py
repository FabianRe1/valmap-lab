"""
bonus.py: the performance bonus of one lab session (MRI or MEG), printed to the terminal
(2026-11-17). Lives at the root of the lab repository (copied there by make_lab_repo.py from
lab_launcher/); run_session.sh runs it as its last step (--last). Standard library only.

Scoring (the same rule as 4_analysis_behav/scripts/04_compute_bonus.py):
  localizer  correct / all attention questions (60); unanswered = wrong
  main task  correct / all main-task questions (72); unanswered = wrong
  session %  the mean of the two
  bonus      session % x 10 EUR, rounded UP to a full euro (9.10 EUR -> 10 EUR); max 10 per session
The MRI and the MEG session are computed separately (they run on different computers); the total
of the two (max 20 EUR) is added up afterwards.

Which files: this computer's data folders (Localizer_MRI/data or Localizer_MEG/data, and
main_task/src/psychopy/data), subject N, files from the session day (the date in the file name),
dry runs only with --dry-run. MRI files also match the participant code when one is given. After
a restart the latest file wins per block; a `_post_exp_completed` file, where there is one,
replaces the others.

  PY bonus.py --last --since 2026-11-17T09:00:00    # the start since then (run_session.sh)
  PY bonus.py --session mri --n 1 --code 27985.cb   # today's files
  PY bonus.py --session meg --n 1 --date 20261111   # a given day (--date all: every day)
"""
import argparse
import csv
import datetime
import fnmatch
import math
import re
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PLANNED = {"localizer": 60, "main task": 72}
MAX_EUR = 10
MAIN_TYPES = {"establish", "value_change", "structure_change", "value_control",
              "structure_control", "tracking", "partial_tracking_value",
              "partial_tracking_structure"}
STAMP = re.compile(r"_(\d{8})-(\d{6})")


def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def session_files(folder, pattern, n, session, code, date, dry_run, keep=None):
    """The files of subject n for one part, oldest first (or the one merged file)."""
    files = []
    for f in sorted(folder.glob(f"n-{n:02d}_*")):    # n-NN_task-... (MEG) or n-NN_sub-CODE_...
        if not fnmatch.fnmatch(f.name, f"*{pattern}"):
            continue
        m = STAMP.search(f.name)
        if not m or ("_dryrun" in f.stem) != dry_run:
            continue
        if date != "all" and m.group(1) != date:
            continue
        if session == "mri" and code and f"_sub-{code}_" not in f.name:
            continue
        if keep is not None and not keep(f):
            continue
        files.append((m.group(1) + m.group(2), f))
    files.sort()
    merged = [f for _, f in files if "_post_exp_completed" in f.stem]
    return merged[-1:] if merged else [f for _, f in files]


def by_block(files, select):
    """{block: [outcomes]} with the latest file winning for every block it has answers in."""
    blocks = {}
    for f in files:                                    # oldest first, so later files overwrite
        found = {}
        for row in read_tsv(f):
            hit = select(row)
            if hit is not None:
                found.setdefault(row["block"], []).append(hit)
        blocks.update(found)
    return blocks


def localizer_answer(row):
    if row.get("event") != "probe":
        return None
    return row.get("correct") == "1"


def main_task_answer(row):
    if row.get("event") not in ("response", "no_response") or row.get("trial_type") not in MAIN_TYPES:
        return None
    return row.get("event") == "response" and row.get("correct") == "1"


def is_modality(modality):
    def keep(path):
        with open(path, encoding="utf-8") as fh:
            head = fh.read(20000)
        return f"modality={modality}" in head
    return keep


def score(session, n, code, date, dry_run):
    loc_dir = ROOT / ("Localizer_MRI" if session == "mri" else "Localizer_MEG") / "data"
    main_dir = ROOT / "main_task" / "src" / "psychopy" / "data"
    loc_pattern = "_localizer_[0-9]*.tsv" if session == "mri" else "_localizer_meg_*.tsv"
    parts = {
        "localizer": (session_files(loc_dir, loc_pattern, n, session, code, date, dry_run),
                      localizer_answer),
        "main task": (session_files(main_dir, "_task-gridvalstruct_*.tsv", n, session, code, date,
                                    dry_run, keep=is_modality("fmri" if session == "mri" else "meg")),
                      main_task_answer),
    }
    results = {}
    for part, (files, select) in parts.items():
        if not files:
            results[part] = None
            continue
        answers = [a for block in by_block(files, select).values() for a in block]
        results[part] = {"correct": sum(answers), "asked": len(answers), "files": files}
    return results


def report(session, n, code, date, dry_run):
    results = score(session, n, code, date, dry_run)
    line = "=" * 58
    print(f"\n{line}\n  BONUS  {session.upper()} session, subject {n}"
          + (f", {date}" if date != "all" else "") + ("   (DRY RUN)" if dry_run else ""))
    print(line)
    shares = {}
    for part, r in results.items():
        if r is None:
            print(f"  {part:10s} no data file for this subject and day yet")
            continue
        total = max(r["asked"], PLANNED[part])
        shares[part] = Fraction(r["correct"], total)
        print(f"  {part:10s} {r['correct']:3d} / {total} correct = {float(100 * shares[part]):6.2f} %"
              + (f"   ({len(r['files'])} files merged)" if len(r["files"]) > 1 else ""))
        if r["asked"] < PLANNED[part]:
            print(f"  {'':10s} WARNING: only {r['asked']} of {PLANNED[part]} questions were asked "
                  "(session not finished?); the rest count as wrong. Check before paying.")
    if len(shares) < 2:
        print(f"  The session bonus follows once both the localizer and the main task are done.")
        print(line)
        return None
    mean = (shares["localizer"] + shares["main task"]) / 2
    exact = mean * MAX_EUR
    eur = math.ceil(exact)                 # exact fractions: no float rounding surprises
    print(f"  {'average':10s} {'':19s}{float(100 * mean):6.2f} %")
    print(f"  bonus      {float(exact):.2f} EUR, rounded up:  PAY {eur} EUR  (of {MAX_EUR})")
    print(line)
    return eur


def last_start(since=""):
    """(session, n, code, date, dry_run) of the part started at or after `since` (ISO time,
    as start_session.py writes it) in data/participant_details/, or a reason why there is none.
    Every row since then must name the same subject, else nothing is guessed."""
    rows = []
    for f in (ROOT / "data" / "participant_details").glob("n-*_details.tsv"):
        rows += [r for r in read_tsv(f) if r.get("started", "") >= since]
    if not rows:
        return "no part was started in this run (dialog cancelled?): no bonus shown"
    who = {(r["session"], r["subject_n"], r.get("code", "")) for r in rows}
    if len(who) > 1:
        return f"more than one subject started since {since}: run bonus.py by hand"
    r = max(rows, key=lambda r: r["started"])
    first = min(rows, key=lambda r: r["started"])
    return (r["session"].lower(), int(r["subject_n"]), r.get("code", ""),
            first["started"][:10].replace("-", ""), r.get("dry_run") == "1")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--last", action="store_true", help="the latest start of start_session.py")
    ap.add_argument("--since", default="", help="with --last: only a start at or after this "
                    "time (YYYY-MM-DDTHH:MM:SS); run_session.sh passes its own start time")
    ap.add_argument("--session", choices=("mri", "meg"))
    ap.add_argument("--n", type=int, help="subject number N")
    ap.add_argument("--code", default="", help="MRI: participant code (MEG files have none)")
    ap.add_argument("--date", default=datetime.date.today().strftime("%Y%m%d"),
                    help="session day YYYYMMDD (default today), or all")
    ap.add_argument("--dry-run", action="store_true", help="score the dry-run files instead")
    a = ap.parse_args()
    if a.last:
        found = last_start(a.since)
        if isinstance(found, str):
            print(f"\nbonus: {found}")
            return 0
        session, n, code, date, dry = found
    elif a.session and a.n:
        session, n, code, date, dry = a.session, a.n, a.code, a.date, a.dry_run
    else:
        ap.error("give --last, or --session and --n")
    try:                                   # never more than a message: the session is over anyway
        report(session, n, code if session == "mri" else "", date, dry)
    except Exception as err:               # noqa: BLE001
        print(f"\nbonus: could not be computed ({type(err).__name__}: {err}); "
              f"run bonus.py --session {session} --n {n} by hand")
    return 0


if __name__ == "__main__":
    sys.exit(main())
