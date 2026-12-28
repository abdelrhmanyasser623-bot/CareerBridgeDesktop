"""CareerBridge Desktop - SQLite database layer (tables, CRUD, queries)."""
import hashlib
import hmac
import os
import secrets
import sqlite3
import sys
from datetime import date

_BASE = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(_BASE, "careerbridge.db")  # next to the .exe / the program

TABLES = {
    "career_paths": ["name", "category", "difficulty", "duration", "required_skills", "status", "description"],
    "skills": ["name", "category", "level", "proficiency", "career_path", "status"],
    "roadmaps": ["name", "career_path", "start_date", "due_date", "progress", "status"],
    "assessments": ["name", "category", "questions", "score", "result", "date"],
    "jobs": ["title", "company", "location", "salary", "job_type", "status", "posted_date", "link"],
    "portfolio": ["name", "description", "skills", "link", "date", "status"],
    "salaries": ["job_title", "location", "experience", "min_salary", "avg_salary", "max_salary"],
}
SEARCH = {
    "career_paths": ["name", "category", "difficulty", "required_skills", "status"],
    "skills": ["name", "category", "level", "career_path", "status"],
    "roadmaps": ["name", "career_path", "status"],
    "assessments": ["name", "category", "result"],
    "jobs": ["title", "company", "location", "job_type", "status"],
    "portfolio": ["name", "description", "skills", "status"],
    "salaries": ["job_title", "location", "experience"],
}
LABELS = {"career_paths": "Career Path", "skills": "Skill", "roadmaps": "Roadmap",
          "assessments": "Assessment", "jobs": "Job", "portfolio": "Project", "salaries": "Salary record"}
NAME_COL = {"career_paths": "name", "skills": "name", "roadmaps": "name", "assessments": "name",
            "jobs": "title", "portfolio": "name", "salaries": "job_title"}
INT_COLS = {"proficiency", "questions", "progress", "min_salary", "avg_salary", "max_salary"}
REAL_COLS = {"score"}


def _coltype(col):
    if col in INT_COLS:
        return "INTEGER DEFAULT 0"
    return "REAL" if col in REAL_COLS else "TEXT DEFAULT ''"


def _hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 120000).hex()


class Database:
    def __init__(self, path=DB_PATH):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self._create()

    def close(self):
        self.conn.close()

    # ---------------------------------------------------------------- schema
    def _create(self):
        c = self.conn
        c.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE, salt TEXT NOT NULL, pw_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        c.execute("CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT)")
        c.execute("""CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, text TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        for table, cols in TABLES.items():
            defs = [f"{col} {_coltype(col)}" for col in cols]
            c.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, {', '.join(defs)},
                created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
        for table, cols in TABLES.items():  # upgrade older databases with new columns
            have = {r[1] for r in c.execute(f"PRAGMA table_info({table})")}
            for col in cols:
                if col not in have:
                    c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {_coltype(col)}")
        c.execute("""CREATE TABLE IF NOT EXISTS roadmap_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
            roadmap_id INTEGER NOT NULL REFERENCES roadmaps(id) ON DELETE CASCADE,
            title TEXT NOT NULL, done INTEGER DEFAULT 0)""")
        c.execute("""CREATE TABLE IF NOT EXISTS learn_progress (
            user_id INTEGER NOT NULL, roadmap TEXT NOT NULL, step TEXT NOT NULL,
            PRIMARY KEY (user_id, roadmap, step))""")
        c.commit()

    # -------------------------------------------------------------- settings
    def get_setting(self, key, default=None):
        r = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r["value"] if r else default

    def set_setting(self, key, value):
        self.conn.execute("INSERT INTO settings(key,value) VALUES(?,?) "
                          "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))
        self.conn.commit()

    # ------------------------------------------------------------------ auth
    def register(self, name, email, password):
        salt = secrets.token_hex(16)
        try:
            cur = self.conn.execute("INSERT INTO users(name,email,salt,pw_hash) VALUES(?,?,?,?)",
                                    (name.strip(), email.strip(), salt, _hash(password, salt)))
        except sqlite3.IntegrityError:
            raise ValueError("This email is already registered.")
        self.conn.commit()
        self.log(cur.lastrowid, "Created account")
        return self.get_user(cur.lastrowid)

    def login(self, email, password):
        r = self.conn.execute("SELECT * FROM users WHERE email=?", (email.strip(),)).fetchone()
        if r and hmac.compare_digest(r["pw_hash"], _hash(password, r["salt"])):
            return {"id": r["id"], "name": r["name"], "email": r["email"]}
        return None

    def get_user(self, uid):
        r = self.conn.execute("SELECT id,name,email FROM users WHERE id=?", (uid,)).fetchone()
        return dict(r)

    def update_profile(self, uid, name):
        self.conn.execute("UPDATE users SET name=? WHERE id=?", (name.strip(), uid))
        self.conn.commit()
        self.log(uid, "Updated account settings")

    def change_password(self, uid, old, new):
        r = self.conn.execute("SELECT salt,pw_hash FROM users WHERE id=?", (uid,)).fetchone()
        if not hmac.compare_digest(r["pw_hash"], _hash(old, r["salt"])):
            raise ValueError("Current password is incorrect.")
        salt = secrets.token_hex(16)
        self.conn.execute("UPDATE users SET salt=?, pw_hash=? WHERE id=?", (salt, _hash(new, salt), uid))
        self.conn.commit()
        self.log(uid, "Changed password")

    # ------------------------------------------------------------------ CRUD
    def log(self, uid, text):
        self.conn.execute("INSERT INTO activities(user_id,text) VALUES(?,?)", (uid, text))
        self.conn.commit()

    def list(self, table, uid, search=""):
        if table == "roadmaps":
            return self._list_roadmaps(uid, search)
        sql, params = f"SELECT * FROM {table} WHERE user_id=?", [uid]
        if search:
            cols = SEARCH[table]
            sql += " AND (" + " OR ".join(f"{c} LIKE ?" for c in cols) + ")"
            params += [f"%{search}%"] * len(cols)
        return self.conn.execute(sql + " ORDER BY id DESC", params).fetchall()

    def _list_roadmaps(self, uid, search=""):
        sql = """SELECT r.id, r.name, r.career_path, r.start_date, r.due_date,
            CASE WHEN COUNT(t.id)>0 THEN CAST(ROUND(100.0*SUM(t.done)/COUNT(t.id)) AS INTEGER) ELSE r.progress END AS progress,
            CASE WHEN r.status!='Completed' AND r.due_date!='' AND r.due_date<date('now','localtime')
                 THEN 'Overdue' ELSE r.status END AS status
            FROM roadmaps r LEFT JOIN roadmap_tasks t ON t.roadmap_id=r.id WHERE r.user_id=?"""
        params = [uid]
        if search:
            sql += " AND (r.name LIKE ? OR r.career_path LIKE ? OR r.status LIKE ?)"
            params += [f"%{search}%"] * 3
        return self.conn.execute(sql + " GROUP BY r.id ORDER BY r.id DESC", params).fetchall()

    def get(self, table, uid, rid):
        return self.conn.execute(f"SELECT * FROM {table} WHERE id=? AND user_id=?", (rid, uid)).fetchone()

    def _clean(self, table, data):
        return {c: data.get(c) for c in TABLES[table] if c in data}

    def add(self, table, uid, data):
        d = self._clean(table, data)
        cols = ["user_id"] + list(d)
        cur = self.conn.execute(
            f"INSERT INTO {table}({','.join(cols)}) VALUES({','.join('?' * len(cols))})", [uid] + list(d.values()))
        self.conn.commit()
        self.log(uid, f"Added {LABELS[table]}: {data.get(NAME_COL[table], '')}")
        return cur.lastrowid

    def update(self, table, uid, rid, data):
        d = self._clean(table, data)
        self.conn.execute(f"UPDATE {table} SET {','.join(c + '=?' for c in d)} WHERE id=? AND user_id=?",
                          list(d.values()) + [rid, uid])
        self.conn.commit()
        self.log(uid, f"Updated {LABELS[table]}: {data.get(NAME_COL[table], '')}")

    def delete(self, table, uid, rid):
        row = self.get(table, uid, rid)
        self.conn.execute(f"DELETE FROM {table} WHERE id=? AND user_id=?", (rid, uid))
        self.conn.commit()
        if row:
            self.log(uid, f"Deleted {LABELS[table]}: {row[NAME_COL[table]]}")

    def names(self, table, uid, col="name"):
        return [r[0] for r in self.conn.execute(
            f"SELECT DISTINCT {col} FROM {table} WHERE user_id=? AND {col}!='' ORDER BY {col}", (uid,))]

    def import_jobs(self, uid, jobs):
        """Insert fetched jobs, skipping ones already saved (same title + company). Returns how many were added."""
        added = 0
        for j in jobs:
            if self.conn.execute("SELECT 1 FROM jobs WHERE user_id=? AND title=? AND company=?",
                                 (uid, j["title"], j["company"])).fetchone():
                continue
            cols = ["user_id"] + list(j)
            self.conn.execute(f"INSERT INTO jobs({','.join(cols)}) VALUES({','.join('?' * len(cols))})",
                              [uid] + list(j.values()))
            added += 1
        self.conn.commit()
        if added:
            self.log(uid, f"Added Job: {added} fetched")
        return added

    # ------------------------------------------------------- learn / skills sync
    def upsert_skill(self, uid, name, category, level, proficiency, career_path, status, overwrite=True):
        r = self.conn.execute("SELECT id, proficiency FROM skills WHERE user_id=? AND name=? COLLATE NOCASE",
                              (uid, name)).fetchone()
        if r:
            prof = proficiency if overwrite else max(r["proficiency"] or 0, proficiency)
            self.conn.execute("UPDATE skills SET category=?, level=?, proficiency=?, career_path=?, status=? WHERE id=?",
                              (category, level, prof, career_path, status, r["id"]))
            self.conn.commit()
            self.log(uid, f"Updated Skill: {name}")
        else:
            self.add("skills", uid, dict(name=name, category=category, level=level, proficiency=proficiency,
                                         career_path=career_path, status=status))

    def delete_learn(self, uid, key, title, steps, remove_skills=False):
        """Delete a user's progress in one learning roadmap (optionally also the skills it added)."""
        self.conn.execute("DELETE FROM learn_progress WHERE user_id=? AND roadmap=?", (uid, key))
        if remove_skills and steps:
            marks = ",".join("?" * len(steps))
            self.conn.execute(f"DELETE FROM skills WHERE user_id=? AND career_path=? AND name COLLATE NOCASE IN ({marks})",
                              (uid, title, *steps))
        self.conn.commit()
        self.log(uid, f"Deleted progress: {title}")

    def remove_path(self, uid, title):
        r = self.conn.execute("SELECT id FROM career_paths WHERE user_id=? AND name=? COLLATE NOCASE", (uid, title)).fetchone()
        if r:
            self.delete("career_paths", uid, r["id"])
        return bool(r)

    def clear_activities(self, uid):
        self.conn.execute("DELETE FROM activities WHERE user_id=?", (uid,))
        self.conn.commit()

    def reset_user_data(self, uid):
        """Delete everything the user saved (the account itself stays)."""
        for table in list(TABLES) + ["roadmap_tasks", "learn_progress", "activities"]:
            self.conn.execute(f"DELETE FROM {table} WHERE user_id=?", (uid,))
        self.conn.commit()

    def delete_account(self, uid):
        self.reset_user_data(uid)
        self.conn.execute("DELETE FROM users WHERE id=?", (uid,))
        self.conn.commit()

    def learn_done(self, uid, key):
        return {r[0] for r in self.conn.execute(
            "SELECT step FROM learn_progress WHERE user_id=? AND roadmap=?", (uid, key))}

    def learn_counts(self, uid):
        return {r[0]: r[1] for r in self.conn.execute(
            "SELECT roadmap, COUNT(*) FROM learn_progress WHERE user_id=? GROUP BY roadmap", (uid,))}

    def toggle_step(self, uid, key, step, done, category, title):
        """Tick/untick a roadmap step; keeps the Skills table in sync."""
        if done:
            self.conn.execute("INSERT OR IGNORE INTO learn_progress(user_id,roadmap,step) VALUES(?,?,?)", (uid, key, step))
            self.conn.commit()
            self.upsert_skill(uid, step, category, "Beginner", 70, title, "Acquired", overwrite=False)
        else:
            self.conn.execute("DELETE FROM learn_progress WHERE user_id=? AND roadmap=? AND step=?", (uid, key, step))
            self.conn.execute("UPDATE skills SET status='Learning' WHERE user_id=? AND name=? COLLATE NOCASE "
                              "AND status='Acquired'", (uid, step))
            self.conn.commit()

    # ----------------------------------------------------------- roadmap tasks
    def list_tasks(self, uid, rid):
        return self.conn.execute("SELECT * FROM roadmap_tasks WHERE roadmap_id=? AND user_id=? ORDER BY id",
                                 (rid, uid)).fetchall()

    def add_task(self, uid, rid, title):
        self.conn.execute("INSERT INTO roadmap_tasks(user_id,roadmap_id,title) VALUES(?,?,?)", (uid, rid, title))
        self._sync(uid, rid)

    def toggle_task(self, uid, tid):
        r = self.conn.execute("SELECT roadmap_id FROM roadmap_tasks WHERE id=? AND user_id=?", (tid, uid)).fetchone()
        self.conn.execute("UPDATE roadmap_tasks SET done=1-done WHERE id=? AND user_id=?", (tid, uid))
        self._sync(uid, r["roadmap_id"])

    def delete_task(self, uid, tid):
        r = self.conn.execute("SELECT roadmap_id FROM roadmap_tasks WHERE id=? AND user_id=?", (tid, uid)).fetchone()
        self.conn.execute("DELETE FROM roadmap_tasks WHERE id=? AND user_id=?", (tid, uid))
        self._sync(uid, r["roadmap_id"])

    def _sync(self, uid, rid):
        total, done = self.conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(done),0) FROM roadmap_tasks WHERE roadmap_id=?", (rid,)).fetchone()
        if total:
            status = "Completed" if done == total else ("In Progress" if done else "Pending")
            self.conn.execute("UPDATE roadmaps SET progress=?, status=? WHERE id=? AND user_id=?",
                              (round(100 * done / total), status, rid, uid))
        self.conn.commit()

    # ------------------------------------------------------------- statistics
    def _count(self, uid, table, where="", params=()):
        sql = f"SELECT COUNT(*) FROM {table} WHERE user_id=?" + (f" AND {where}" if where else "")
        return self.conn.execute(sql, (uid, *params)).fetchone()[0]

    def dashboard(self, uid, months=6):
        c = self.conn
        data = {
            "paths": self._count(uid, "career_paths"),
            "skills": self._count(uid, "skills", "status='Acquired'"),
            "assessments": self._count(uid, "assessments", "result IN ('Passed','Failed')"),
            "roadmaps": self._count(uid, "roadmaps", "status='In Progress'"),
        }
        data["roadmap_counts"] = {s: self._count(uid, "roadmaps", "status=?", (s,))
                                  for s in ("Pending", "In Progress", "Completed")}
        data["recent_assessments"] = c.execute(
            "SELECT * FROM assessments WHERE user_id=? ORDER BY date DESC, id DESC LIMIT 5", (uid,)).fetchall()
        data["jobs"] = c.execute(
            "SELECT * FROM jobs WHERE user_id=? AND status IN ('Saved','Interview','Offer') "
            "ORDER BY id DESC LIMIT 5", (uid,)).fetchall()
        data["activities"] = c.execute(
            "SELECT * FROM activities WHERE user_id=? ORDER BY id DESC LIMIT 6", (uid,)).fetchall()
        data["deadlines"] = c.execute(
            "SELECT name, due_date FROM roadmaps WHERE user_id=? AND status!='Completed' AND due_date!='' "
            "ORDER BY due_date LIMIT 5", (uid,)).fetchall()
        data["trend"] = self.score_trend(uid, months)
        return data

    def reminders(self, uid, days=7):
        return self.conn.execute(
            "SELECT name, due_date FROM roadmaps WHERE user_id=? AND status!='Completed' AND due_date!='' "
            "AND due_date<=date('now','localtime',?) ORDER BY due_date", (uid, f"+{days} days")).fetchall()

    def score_trend(self, uid, months=6):
        rows = self.conn.execute(
            "SELECT substr(date,1,7) m, ROUND(AVG(score),1) a FROM assessments "
            "WHERE user_id=? AND date!='' AND score IS NOT NULL GROUP BY m ORDER BY m DESC LIMIT ?",
            (uid, months)).fetchall()
        return [(r["m"], r["a"]) for r in reversed(rows)]

    def reports(self, uid):
        n = lambda t, w="", p=(): self._count(uid, t, w, p)
        frac = lambda a, b: (a / b) if b else 0
        pt = n("career_paths")
        career = [("Total paths", pt, None)] + [
            (s, n("career_paths", "status=?", (s,)), frac(n("career_paths", "status=?", (s,)), pt))
            for s in ("Planned", "In Progress", "Completed")]
        st = n("skills")
        avg = self.conn.execute("SELECT COALESCE(AVG(proficiency),0) FROM skills WHERE user_id=?", (uid,)).fetchone()[0]
        skills = [("Total skills", st, None)] + [
            (s, n("skills", "status=?", (s,)), frac(n("skills", "status=?", (s,)), st))
            for s in ("Acquired", "Learning", "Not Started")] + [("Average proficiency", f"{avg:.0f}%", avg / 100)]
        at = n("assessments")
        sc = self.conn.execute("SELECT COALESCE(AVG(score),0) FROM assessments WHERE user_id=? AND score IS NOT NULL",
                               (uid,)).fetchone()[0]
        assess = [("Total assessments", at, None),
                  ("Passed", n("assessments", "result='Passed'"), frac(n("assessments", "result='Passed'"), at)),
                  ("Failed", n("assessments", "result='Failed'"), frac(n("assessments", "result='Failed'"), at)),
                  ("Pending", n("assessments", "result='Pending'"), frac(n("assessments", "result='Pending'"), at)),
                  ("Average score", f"{sc:.1f}", sc / 100)]
        rt = n("roadmaps")
        tt = self.conn.execute("SELECT COUNT(*), COALESCE(SUM(done),0) FROM roadmap_tasks WHERE user_id=?",
                               (uid,)).fetchone()
        learn = [("Total roadmaps", rt, None)] + [
            (s, n("roadmaps", "status=?", (s,)), frac(n("roadmaps", "status=?", (s,)), rt))
            for s in ("In Progress", "Completed")] + [
            ("Tasks completed", f"{tt[1]} / {tt[0]}", frac(tt[1], tt[0])),
            ("Portfolio projects", n("portfolio"), None)]
        return {"Career Progress": career, "Skills Progress": skills,
                "Assessment Results": assess, "Learning Statistics": learn}

    # ----------------------------------------------------------------- backup
    def backup(self, dest):
        out = sqlite3.connect(dest)
        try:
            self.conn.backup(out)
        finally:
            out.close()
