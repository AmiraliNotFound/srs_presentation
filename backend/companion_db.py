"""SQLite persistence layer for audience login, real-time tracking, quizzes, and state."""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class CompanionDB:
    """Thread-safe SQLite store for SRS audience sessions, quiz votes, and telemetry."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.execute("PRAGMA journal_mode=WAL;")
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'student',
                    roster_name TEXT NOT NULL DEFAULT '',
                    session_version INTEGER NOT NULL DEFAULT 1,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL,
                    last_slide_id TEXT DEFAULT 'SLIDE-01',
                    last_slide_index INTEGER DEFAULT 0,
                    follow_live INTEGER DEFAULT 1,
                    slides_visited_json TEXT NOT NULL DEFAULT '[]',
                    links_clicked_json TEXT NOT NULL DEFAULT '[]'
                );

                CREATE TABLE IF NOT EXISTS quiz_votes (
                    quiz_id TEXT NOT NULL,
                    student_id TEXT NOT NULL,
                    option_id TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (quiz_id, student_id)
                );

                CREATE TABLE IF NOT EXISTS audience_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    full_name TEXT DEFAULT '',
                    event_type TEXT NOT NULL,
                    detail TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS kv_state (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL
                );
                """
            )
            cols = {
                r["name"]
                for r in self._conn.execute("PRAGMA table_info(students)").fetchall()
            }
            if "role" not in cols:
                self._conn.execute(
                    "ALTER TABLE students ADD COLUMN role TEXT NOT NULL DEFAULT 'student'"
                )
            if "roster_name" not in cols:
                self._conn.execute(
                    "ALTER TABLE students ADD COLUMN roster_name TEXT NOT NULL DEFAULT ''"
                )
            self._conn.commit()

    def _log_event_unlocked(
        self, student_id: str, full_name: str, event_type: str, detail: str = ""
    ) -> None:
        self._conn.execute(
            """
            INSERT INTO audience_events (student_id, full_name, event_type, detail, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, full_name, event_type, detail[:300], utc_now_iso()),
        )

    def upsert_student_login(
        self,
        student_id: str,
        full_name: str,
        role: str = "student",
        roster_name: str = "",
        slide_index: int = 0,
        slide_id: str = "SLIDE-01",
    ) -> dict[str, Any]:
        now = utc_now_iso()
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
            if row is None:
                visited = [slide_id] if slide_id else []
                self._conn.execute(
                    """
                    INSERT INTO students (
                        student_id, full_name, role, roster_name, session_version,
                        first_seen, last_seen, last_slide_id, last_slide_index,
                        follow_live, slides_visited_json, links_clicked_json
                    ) VALUES (?, ?, ?, ?, 1, ?, ?, ?, ?, 1, ?, '[]')
                    """,
                    (
                        student_id,
                        full_name,
                        role,
                        roster_name,
                        now,
                        now,
                        slide_id,
                        slide_index,
                        json.dumps(visited),
                    ),
                )
                version = 1
            else:
                version = int(row["session_version"])
                visited = json.loads(row["slides_visited_json"] or "[]")
                if slide_id and slide_id not in visited:
                    visited.append(slide_id)
                self._conn.execute(
                    """
                    UPDATE students
                    SET full_name = ?, role = ?, roster_name = ?, last_seen = ?, slides_visited_json = ?
                    WHERE student_id = ?
                    """,
                    (full_name, role, roster_name, now, json.dumps(visited), student_id),
                )
            self._log_event_unlocked(
                student_id, full_name, "LOGIN", f"{role.upper()} at {slide_id}"
            )
            self._conn.commit()
            return {
                "studentId": student_id,
                "fullName": full_name,
                "role": role,
                "rosterName": roster_name,
                "sessionVersion": version,
            }

    def get_student(self, student_id: str) -> dict[str, Any] | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
            if row is None:
                return None
            return dict(row)

    def touch_student_presence(self, student_id: str, event_type: str | None = None, detail: str = "") -> None:
        now = utc_now_iso()
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
            if row is None:
                return
            self._conn.execute(
                "UPDATE students SET last_seen = ? WHERE student_id = ?",
                (now, student_id),
            )
            if event_type:
                self._log_event_unlocked(student_id, row["full_name"], event_type, detail)
            self._conn.commit()

    def record_slide_view(
        self,
        student_id: str,
        slide_index: int,
        slide_id: str,
        follow_live: bool,
        log_event: bool = True,
    ) -> None:
        now = utc_now_iso()
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name, last_slide_id, slides_visited_json FROM students WHERE student_id = ?",
                (student_id,),
            ).fetchone()
            if row is None:
                return
            visited = json.loads(row["slides_visited_json"] or "[]")
            if slide_id and slide_id not in visited:
                visited.append(slide_id)
            changed = row["last_slide_id"] != slide_id
            self._conn.execute(
                """
                UPDATE students
                SET last_seen = ?, last_slide_id = ?, last_slide_index = ?,
                    follow_live = ?, slides_visited_json = ?
                WHERE student_id = ?
                """,
                (
                    now,
                    slide_id,
                    slide_index,
                    1 if follow_live else 0,
                    json.dumps(visited),
                    student_id,
                ),
            )
            if log_event and changed:
                mode = "live" if follow_live else "browsing"
                self._log_event_unlocked(
                    student_id, row["full_name"], "SLIDE_VIEW", f"{slide_id} ({mode})"
                )
            self._conn.commit()

    def record_link_click(self, student_id: str, label: str, url: str) -> None:
        now = utc_now_iso()
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name, links_clicked_json FROM students WHERE student_id = ?",
                (student_id,),
            ).fetchone()
            if row is None:
                return
            links = json.loads(row["links_clicked_json"] or "[]")
            entry = f"{label}"
            if entry not in links:
                links.append(entry)
            self._conn.execute(
                "UPDATE students SET last_seen = ?, links_clicked_json = ? WHERE student_id = ?",
                (now, json.dumps(links), student_id),
            )
            self._log_event_unlocked(
                student_id, row["full_name"], "LINK_CLICK", f"{label} -> {url}"
            )
            self._conn.commit()

    def record_vote(self, quiz_id: str, student_id: str, option_id: str) -> None:
        now = utc_now_iso()
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name FROM students WHERE student_id = ?", (student_id,)
            ).fetchone()
            full_name = row["full_name"] if row else ""
            self._conn.execute(
                """
                INSERT INTO quiz_votes (quiz_id, student_id, option_id, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(quiz_id, student_id)
                DO UPDATE SET option_id = excluded.option_id, updated_at = excluded.updated_at
                """,
                (quiz_id, student_id, option_id, now),
            )
            if row is not None:
                self._conn.execute(
                    "UPDATE students SET last_seen = ? WHERE student_id = ?",
                    (now, student_id),
                )
            self._log_event_unlocked(
                student_id, full_name, "QUIZ_VOTE", f"{quiz_id}: Option {option_id}"
            )
            self._conn.commit()

    def clear_quiz_votes(self, quiz_id: str) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM quiz_votes WHERE quiz_id = ?", (quiz_id,))
            self._conn.commit()

    def get_all_votes(self) -> dict[str, dict[str, str]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT quiz_id, student_id, option_id FROM quiz_votes"
            ).fetchall()
            out: dict[str, dict[str, str]] = {}
            for r in rows:
                out.setdefault(r["quiz_id"], {})[r["student_id"]] = r["option_id"]
            return out

    def get_student_votes(self, student_id: str) -> dict[str, str]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT quiz_id, option_id FROM quiz_votes WHERE student_id = ?",
                (student_id,),
            ).fetchall()
            return {r["quiz_id"]: r["option_id"] for r in rows}

    def kick_student(self, student_id: str) -> bool:
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name, session_version FROM students WHERE student_id = ?",
                (student_id,),
            ).fetchone()
            if row is None:
                return False
            new_ver = int(row["session_version"]) + 1
            self._conn.execute(
                "UPDATE students SET session_version = ? WHERE student_id = ?",
                (new_ver, student_id),
            )
            self._log_event_unlocked(
                student_id, row["full_name"], "KICKED", "Session revoked by manager"
            )
            self._conn.commit()
            return True

    def delete_student(self, student_id: str) -> bool:
        with self._lock:
            row = self._conn.execute(
                "SELECT full_name FROM students WHERE student_id = ?",
                (student_id,),
            ).fetchone()
            if row is None:
                return False
            self._conn.execute("DELETE FROM quiz_votes WHERE student_id = ?", (student_id,))
            self._conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
            self._log_event_unlocked(
                student_id, row["full_name"], "REMOVED", "Removed from roster by manager"
            )
            self._conn.commit()
            return True

    def get_roster(
        self,
        online_counts: dict[str, int],
        quiz_definitions: dict[str, dict[str, Any]],
    ) -> list[dict[str, Any]]:
        with self._lock:
            students = self._conn.execute(
                "SELECT * FROM students ORDER BY last_seen DESC"
            ).fetchall()
            votes_rows = self._conn.execute(
                "SELECT quiz_id, student_id, option_id, updated_at FROM quiz_votes"
            ).fetchall()

        votes_by_student: dict[str, dict[str, dict[str, Any]]] = {}
        for v in votes_rows:
            qid = v["quiz_id"]
            correct = quiz_definitions.get(qid, {}).get("correct")
            votes_by_student.setdefault(v["student_id"], {})[qid] = {
                "option": v["option_id"],
                "correct": bool(correct and v["option_id"] == correct),
                "updatedAt": v["updated_at"],
            }

        roster: list[dict[str, Any]] = []
        for s in students:
            sid = s["student_id"]
            visited = json.loads(s["slides_visited_json"] or "[]")
            links = json.loads(s["links_clicked_json"] or "[]")
            svotes = votes_by_student.get(sid, {})
            score = sum(1 for item in svotes.values() if item["correct"])
            roster.append(
                {
                    "studentId": sid,
                    "fullName": s["full_name"],
                    "role": s["role"] if "role" in s.keys() else "student",
                    "rosterName": s["roster_name"] if "roster_name" in s.keys() else "",
                    "online": online_counts.get(sid, 0) > 0,
                    "connections": online_counts.get(sid, 0),
                    "firstSeen": s["first_seen"],
                    "lastSeen": s["last_seen"],
                    "lastSlideId": s["last_slide_id"],
                    "lastSlideIndex": s["last_slide_index"],
                    "followLive": bool(s["follow_live"]),
                    "slidesVisited": visited,
                    "slidesVisitedCount": len(visited),
                    "linksClicked": links,
                    "linksClickedCount": len(links),
                    "votes": svotes,
                    "score": score,
                    "totalQuizzes": len(quiz_definitions),
                }
            )
        return roster

    def get_recent_events(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT id, student_id, full_name, event_type, detail, created_at
                FROM audience_events
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [
                {
                    "id": r["id"],
                    "studentId": r["student_id"],
                    "fullName": r["full_name"],
                    "eventType": r["event_type"],
                    "detail": r["detail"],
                    "createdAt": r["created_at"],
                }
                for r in rows
            ]

    def load_state(self, key: str, default: Any = None) -> Any:
        with self._lock:
            row = self._conn.execute(
                "SELECT value_json FROM kv_state WHERE key = ?", (key,)
            ).fetchone()
            if row is None:
                return default
            try:
                return json.loads(row["value_json"])
            except Exception:
                return default

    def save_state(self, key: str, value: Any) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO kv_state (key, value_json) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value_json = excluded.value_json
                """,
                (key, json.dumps(value)),
            )
            self._conn.commit()
