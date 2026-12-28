"""CareerBridge Desktop - automatic tasks: scheduled backups, weekly report, daily learning plan."""
import glob
import os
from datetime import date, datetime, timedelta

import catalog
import database
import export


def due(db, key, hours, first=True):
    """True when the last run stored in settings is older than `hours` (or never ran and first=True)."""
    v = db.get_setting(key)
    if not v:
        return first
    try:
        return datetime.now() - datetime.fromisoformat(v) >= timedelta(hours=hours)
    except ValueError:
        return True


def mark(db, key):
    db.set_setting(key, datetime.now().isoformat(timespec="seconds"))


def folder(name):
    path = os.path.join(database._BASE, name)
    os.makedirs(path, exist_ok=True)
    return path


def auto_backup(db, keep=7):
    path = os.path.join(folder("backups"), datetime.now().strftime("careerbridge_%Y%m%d_%H%M%S_%f.db"))
    db.backup(path)
    for old in sorted(glob.glob(os.path.join(folder("backups"), "careerbridge_*.db")))[:-keep]:
        try:
            os.remove(old)
        except OSError:
            pass
    return path


def weekly_report(db, uid):
    sections = db.reports(uid)
    base = os.path.join(folder("reports"), "CareerBridge_Report_" + date.today().isoformat())
    try:
        export.write_report_pdf(base + ".pdf", sections)
        return base + ".pdf"
    except ImportError:  # reportlab missing: plain text fallback
        with open(base + ".txt", "w", encoding="utf-8") as f:
            for title, rows in sections.items():
                f.write(title + "\n" + "\n".join(f"  {l}: {v}" for l, v, _ in rows) + "\n\n")
        return base + ".txt"


def daily_plan(db, uid, n=3):
    """Next unticked steps from the roadmaps the user is working on -> [(roadmap, step)]."""
    counts = db.learn_counts(uid)
    started = sorted((k for k, c in counts.items() if k in catalog.BY_KEY and 0 < c < catalog.BY_KEY[k]["total"]),
                     key=lambda k: -counts[k] / catalog.BY_KEY[k]["total"])
    if not started:  # nothing started: use the user's chosen paths, else Python
        mine = [catalog.BY_TITLE[x.lower()]["key"] for x in db.names("career_paths", uid) if x.lower() in catalog.BY_TITLE]
        started = [k for k in mine if counts.get(k, 0) < catalog.BY_KEY[k]["total"]] or ["python"]
    plan, cap = [], (n if len(started) == 1 else 2)
    for k in started:
        rm, done, per = catalog.BY_KEY[k], db.learn_done(uid, k), 0
        for _, steps in rm["stages"]:
            for s in steps:
                if s not in done and per < cap and len(plan) < n:
                    plan.append((rm, s))
                    per += 1
    return plan[:n]


def delete_generated_files():
    """Delete every automatic backup and weekly report file. Returns how many files were removed."""
    n = 0
    for name, pattern in (("backups", "careerbridge_*.db"), ("reports", "CareerBridge_Report_*")):
        for f in glob.glob(os.path.join(folder(name), pattern)):
            try:
                os.remove(f)
                n += 1
            except OSError:
                pass
    return n
