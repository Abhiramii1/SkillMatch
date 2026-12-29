"""
SkillMatch - Desktop Internship Matching & Application Tracker
Run: python app/main.py
Uses only Python's standard library (Tkinter + SQLite).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "skillmatch.db"

SEED_INTERNSHIPS = [
    ("QA Automation Intern", "Northstar Labs", "Bengaluru", "QA,Python,Playwright,Pytest,SQL", "Build and maintain automated web tests.", "Offline"),
    ("Python Developer Intern", "ByteBridge", "Bengaluru", "Python,Git,SQLite,REST API", "Develop Python features and integrate APIs.", "Hybrid"),
    ("Data Analyst Intern", "InsightWorks", "Bengaluru", "Python,SQL,Excel,Power BI", "Clean datasets and prepare business reports.", "Hybrid"),
    ("Software Testing Intern", "QualityNest", "Bengaluru", "Manual Testing,Test Cases,SQL,API Testing", "Design test cases and validate application workflows.", "Offline"),
    ("Junior Backend Intern", "CloudKite", "Remote", "Python,REST API,SQLite,Git", "Implement backend endpoints and data access.", "Remote"),
]


class SkillMatchDB:
    def __init__(self, path: Path = DB_PATH):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._setup()

    def _setup(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT NOT NULL DEFAULT 'Student',
            education TEXT NOT NULL DEFAULT 'B.Tech Computer Science',
            skills TEXT NOT NULL DEFAULT 'Python, SQL, Manual Testing'
        );
        CREATE TABLE IF NOT EXISTS internships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            company TEXT NOT NULL,
            location TEXT NOT NULL,
            skills TEXT NOT NULL,
            description TEXT NOT NULL,
            mode TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            internship_id INTEGER NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'Interested',
            notes TEXT DEFAULT '',
            FOREIGN KEY(internship_id) REFERENCES internships(id)
        );
        INSERT OR IGNORE INTO profile(id, name, education, skills)
        VALUES (1, 'Your Name', 'B.Tech Computer Science', 'Python, SQL, Manual Testing');
        """)
        count = self.conn.execute("SELECT COUNT(*) FROM internships").fetchone()[0]
        if count == 0:
            self.conn.executemany(
                "INSERT INTO internships(role,company,location,skills,description,mode) VALUES(?,?,?,?,?,?)",
                SEED_INTERNSHIPS,
            )
        self.conn.commit()

    def profile(self):
        return self.conn.execute("SELECT * FROM profile WHERE id=1").fetchone()

    def save_profile(self, name, education, skills):
        self.conn.execute(
            "UPDATE profile SET name=?, education=?, skills=? WHERE id=1",
            (name.strip() or "Student", education.strip(), skills.strip()),
        )
        self.conn.commit()

    def internships(self, query=""):
        q = f"%{query.strip()}%"
        return self.conn.execute("""
            SELECT i.*, a.status AS application_status
            FROM internships i
            LEFT JOIN applications a ON a.internship_id=i.id
            WHERE i.role LIKE ? OR i.company LIKE ? OR i.location LIKE ? OR i.skills LIKE ?
            ORDER BY i.id
        """, (q, q, q, q)).fetchall()

    def track(self, internship_id, status="Interested"):
        self.conn.execute("""
            INSERT INTO applications(internship_id,status) VALUES(?,?)
            ON CONFLICT(internship_id) DO UPDATE SET status=excluded.status
        """, (internship_id, status))
        self.conn.commit()

    def applications(self):
        return self.conn.execute("""
            SELECT a.id, a.status, a.notes, i.role, i.company, i.location
            FROM applications a JOIN internships i ON i.id=a.internship_id
            ORDER BY a.id DESC
        """).fetchall()

    def close(self):
        self.conn.close()


def parse_skills(value: str) -> set[str]:
    return {part.strip().lower() for part in value.split(",") if part.strip()}


def match_score(student_skills: str, role_skills: str) -> tuple[int, list[str], list[str]]:
    mine = parse_skills(student_skills)
    required = parse_skills(role_skills)
    if not required:
        return 0, [], []
    matched = sorted(mine & required)
    missing = sorted(required - mine)
    return round(100 * len(matched) / len(required)), matched, missing


class SkillMatchApp(tk.Tk):
    BG = "#f3f6fb"
    NAV = "#17243a"
    ACCENT = "#3867d6"
    TEXT = "#1d2a3b"
    MUTED = "#64748b"

    def __init__(self):
        super().__init__()
        self.title("SkillMatch | Internship Intelligence")
        self.geometry("1120x720")
        self.minsize(940, 620)
        self.configure(bg=self.BG)
        self.db = SkillMatchDB()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self._style()
        self._layout()
        self.show_dashboard()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background="white", fieldbackground="white",
                        foreground=self.TEXT, rowheight=34, borderwidth=0)
        style.configure("Treeview.Heading", background="#e8eef8", foreground=self.TEXT,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#dbeafe")],
                  foreground=[("selected", self.TEXT)])
        style.configure("TCombobox", padding=6)

    def _layout(self):
        self.sidebar = tk.Frame(self, bg=self.NAV, width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Label(self.sidebar, text="✦  SkillMatch", bg=self.NAV, fg="white",
                 font=("Segoe UI", 19, "bold")).pack(anchor="w", padx=22, pady=(28, 5))
        tk.Label(self.sidebar, text="INTERNSHIP WORKSPACE", bg=self.NAV, fg="#9fb0ca",
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=24, pady=(0, 28))
        for label, command in [
            ("Overview", self.show_dashboard),
            ("Find internships", self.show_internships),
            ("My applications", self.show_applications),
            ("My profile", self.show_profile),
        ]:
            b = tk.Button(self.sidebar, text="   " + label, command=command, anchor="w",
                          bg=self.NAV, fg="#dce6f5", activebackground="#2b3e5d",
                          activeforeground="white", relief="flat", bd=0,
                          font=("Segoe UI", 10), padx=12, pady=13, cursor="hand2")
            b.pack(fill="x", padx=10, pady=2)
        tk.Label(self.sidebar, text="SKILL-BASED MATCHING\nLOCAL SQLITE DATABASE",
                 bg=self.NAV, fg="#91a2bc", justify="left",
                 font=("Segoe UI", 8),).pack(side="bottom", anchor="w", padx=24, pady=24)

        self.main = tk.Frame(self, bg=self.BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main, bg="white", height=68)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self.page_title = tk.Label(self.header, text="Overview", bg="white", fg=self.TEXT,
                                   font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=28)
        self.header_hint = tk.Label(self.header, text="Your internship search, organized.",
                                    bg="white", fg=self.MUTED, font=("Segoe UI", 9))
        self.header_hint.pack(side="right", padx=28)
        self.content = tk.Frame(self.main, bg=self.BG)
        self.content.pack(fill="both", expand=True, padx=26, pady=22)

    def clear(self, title, hint=""):
        for child in self.content.winfo_children():
            child.destroy()
        self.page_title.config(text=title)
        self.header_hint.config(text=hint)

    def card(self, parent, title, value, subtitle):
        frame = tk.Frame(parent, bg="white", highlightthickness=1, highlightbackground="#e3eaf3")
        tk.Label(frame, text=title.upper(), bg="white", fg=self.MUTED,
                 font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=17, pady=(15, 4))
        tk.Label(frame, text=value, bg="white", fg=self.TEXT,
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=17)
        tk.Label(frame, text=subtitle, bg="white", fg=self.MUTED,
                 font=("Segoe UI", 8)).pack(anchor="w", padx=17, pady=(2, 15))
        return frame

    def show_dashboard(self):
        self.clear("Overview", "A clearer path from skills to opportunities.")
        profile = self.db.profile()
        skills = parse_skills(profile["skills"])
        opportunities = self.db.internships()
        applications = self.db.applications()
        scores = [match_score(profile["skills"], x["skills"])[0] for x in opportunities]
        top = max(scores) if scores else 0
        row = tk.Frame(self.content, bg=self.BG)
        row.pack(fill="x")
        for title, value, sub in [
            ("Opportunities", str(len(opportunities)), "In your local catalogue"),
            ("Applications tracked", str(len(applications)), "Your saved progress"),
            ("Best skill match", f"{top}%", "Across available roles"),
        ]:
            self.card(row, title, value, sub).pack(side="left", fill="x", expand=True, padx=(0, 12))
        welcome = tk.Frame(self.content, bg="white", highlightthickness=1, highlightbackground="#e3eaf3")
        welcome.pack(fill="x", pady=18)
        tk.Label(welcome, text=f"Welcome, {profile['name']}", bg="white", fg=self.TEXT,
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(welcome, text="Your profile skills", bg="white", fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", padx=20)
        tk.Label(welcome, text=profile["skills"] or "Add skills in My profile",
                 bg="white", fg=self.ACCENT, font=("Segoe UI", 11, "bold"),
                 wraplength=760, justify="left").pack(anchor="w", padx=20, pady=(5, 18))
        tk.Label(self.content, text="Top matching opportunities", bg=self.BG, fg=self.TEXT,
                 font=("Segoe UI", 13, "bold")).pack(anchor="w", pady=(0, 10))
        ranked = sorted(opportunities, key=lambda x: match_score(profile["skills"], x["skills"])[0], reverse=True)[:3]
        for item in ranked:
            score, matched, missing = match_score(profile["skills"], item["skills"])
            line = tk.Frame(self.content, bg="white", highlightthickness=1, highlightbackground="#e3eaf3")
            line.pack(fill="x", pady=4)
            tk.Label(line, text=item["role"], bg="white", fg=self.TEXT,
                     font=("Segoe UI", 10, "bold")).pack(side="left", padx=15, pady=13)
            tk.Label(line, text=f"{item['company']}  •  {item['location']}", bg="white",
                     fg=self.MUTED, font=("Segoe UI", 9)).pack(side="left", padx=12)
            tk.Label(line, text=f"{score}% match", bg="#eaf1ff", fg=self.ACCENT,
                     font=("Segoe UI", 9, "bold"), padx=10, pady=5).pack(side="right", padx=14)

    def show_internships(self):
        self.clear("Find internships", "Compare opportunities against your current skills.")
        top = tk.Frame(self.content, bg=self.BG)
        top.pack(fill="x", pady=(0, 12))
        search = tk.StringVar()
        entry = tk.Entry(top, textvariable=search, font=("Segoe UI", 10), relief="solid", bd=1)
        entry.pack(side="left", fill="x", expand=True, ipady=8)
        tk.Button(top, text="Search", command=lambda: populate(), bg=self.ACCENT, fg="white",
                  relief="flat", padx=18, pady=8).pack(side="left", padx=8)
        holder = tk.Frame(self.content, bg=self.BG)
        holder.pack(fill="both", expand=True)

        def populate():
            for child in holder.winfo_children():
                child.destroy()
            profile = self.db.profile()
            items = self.db.internships(search.get())
            if not items:
                tk.Label(holder, text="No matching opportunities found.", bg=self.BG,
                         fg=self.MUTED).pack(anchor="w", pady=20)
            for item in items:
                score, matched, missing = match_score(profile["skills"], item["skills"])
                box = tk.Frame(holder, bg="white", highlightthickness=1, highlightbackground="#e3eaf3")
                box.pack(fill="x", pady=5)
                head = tk.Frame(box, bg="white")
                head.pack(fill="x", padx=16, pady=(12, 4))
                tk.Label(head, text=item["role"], bg="white", fg=self.TEXT,
                         font=("Segoe UI", 11, "bold")).pack(side="left")
                tk.Label(head, text=f"{score}% MATCH", bg="#eaf1ff", fg=self.ACCENT,
                         font=("Segoe UI", 8, "bold"), padx=9, pady=4).pack(side="right")
                tk.Label(box, text=f"{item['company']}  •  {item['location']}  •  {item['mode']}",
                         bg="white", fg=self.MUTED, font=("Segoe UI", 9)).pack(anchor="w", padx=16)
                tk.Label(box, text=item["description"], bg="white", fg=self.TEXT,
                         font=("Segoe UI", 9), wraplength=760, justify="left").pack(anchor="w", padx=16, pady=5)
                tk.Label(box, text=f"Required: {item['skills']}", bg="white", fg=self.MUTED,
                         font=("Segoe UI", 8), wraplength=760, justify="left").pack(anchor="w", padx=16)
                matched_text = ", ".join(matched) if matched else "None yet"
                missing_text = ", ".join(missing) if missing else "None"
                tk.Label(box, text=f"Matched: {matched_text}    |    Skills to build: {missing_text}",
                         bg="white", fg="#35634b", font=("Segoe UI", 8),
                         wraplength=760, justify="left").pack(anchor="w", padx=16, pady=5)
                status = item["application_status"] or "Not tracked"
                actions = tk.Frame(box, bg="white")
                actions.pack(fill="x", padx=16, pady=(3, 12))
                tk.Label(actions, text=f"Status: {status}", bg="white", fg=self.MUTED,
                         font=("Segoe UI", 8)).pack(side="left")
                tk.Button(actions, text="Track opportunity",
                          command=lambda iid=item["id"]: (self.db.track(iid), messagebox.showinfo("SkillMatch", "Opportunity added to your tracker."), self.show_internships()),
                          bg=self.ACCENT, fg="white", relief="flat", padx=12, pady=5).pack(side="right")
        entry.bind("<Return>", lambda _e: populate())
        populate()

    def show_applications(self):
        self.clear("My applications", "Track the progress of opportunities you are pursuing.")
        rows = self.db.applications()
        if not rows:
            tk.Label(self.content, text="No opportunities tracked yet. Open Find internships and select Track opportunity.",
                     bg=self.BG, fg=self.MUTED, wraplength=700).pack(anchor="w", pady=20)
            return
        columns = ("role", "company", "location", "status")
        tree = ttk.Treeview(self.content, columns=columns, show="headings")
        for col, label, width in [
            ("role", "ROLE", 260), ("company", "COMPANY", 190),
            ("location", "LOCATION", 150), ("status", "STATUS", 150)
        ]:
            tree.heading(col, text=label)
            tree.column(col, width=width, anchor="w")
        tree.pack(fill="both", expand=True)
        id_map = {}
        for row in rows:
            iid = tree.insert("", "end", values=(row["role"], row["company"], row["location"], row["status"]))
            id_map[iid] = row
        controls = tk.Frame(self.content, bg=self.BG)
        controls.pack(fill="x", pady=12)
        tk.Label(controls, text="Update selected status:", bg=self.BG, fg=self.TEXT).pack(side="left")
        choice = tk.StringVar(value="Applied")
        ttk.Combobox(controls, textvariable=choice, state="readonly",
                     values=["Interested", "Applied", "Interview", "Offer", "Rejected", "Withdrawn"],
                     width=16).pack(side="left", padx=10)
        def update():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("SkillMatch", "Select an application first.")
                return
            self.db.track(id_map[selected[0]]["id"] if "id" in id_map[selected[0]].keys() else self._internship_id(id_map[selected[0]]), choice.get())
            self.show_applications()
        tk.Button(controls, text="Update status", command=update, bg=self.ACCENT, fg="white",
                  relief="flat", padx=14, pady=7).pack(side="left")

    def _internship_id(self, row):
        result = self.db.conn.execute(
            "SELECT id FROM internships WHERE role=? AND company=?",
            (row["role"], row["company"])
        ).fetchone()
        return result["id"]

    def show_profile(self):
        self.clear("My profile", "Keep your skills current to improve matching quality.")
        p = self.db.profile()
        panel = tk.Frame(self.content, bg="white", highlightthickness=1, highlightbackground="#e3eaf3")
        panel.pack(fill="x")
        fields = {}
        for label, key in [("Name", "name"), ("Education", "education"), ("Skills (comma-separated)", "skills")]:
            tk.Label(panel, text=label, bg="white", fg=self.TEXT,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(16, 5))
            var = tk.StringVar(value=p[key])
            ent = tk.Entry(panel, textvariable=var, font=("Segoe UI", 10), relief="solid", bd=1)
            ent.pack(fill="x", padx=20, ipady=8)
            fields[key] = var
        tk.Label(panel, text="Tip: use skill names such as Python, SQL, Playwright, Manual Testing, Git.",
                 bg="white", fg=self.MUTED, font=("Segoe UI", 8)).pack(anchor="w", padx=20, pady=12)
        def save():
            self.db.save_profile(fields["name"].get(), fields["education"].get(), fields["skills"].get())
            messagebox.showinfo("SkillMatch", "Profile saved successfully.")
            self.show_profile()
        tk.Button(panel, text="Save profile", command=save, bg=self.ACCENT, fg="white",
                  relief="flat", padx=18, pady=9).pack(anchor="w", padx=20, pady=(0, 20))

    def on_close(self):
        self.db.close()
        self.destroy()


if __name__ == "__main__":
    SkillMatchApp().mainloop()
