"""FastAPI + WebSocket Companion Server for Live SRS Presentation, Audience Auth, & Management."""
from __future__ import annotations

import base64
import csv
import hashlib
import hmac
import html
import io
import json
import os
import re
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

from fastapi import (
    FastAPI,
    HTTPException,
    Query,
    Request,
    Response,
    WebSocket,
    WebSocketDisconnect,
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.companion_content import SLIDE_CONTENT
from backend.companion_db import CompanionDB
from backend.student_roster import STUDENT_ROSTER, normalize_student_id

ROOT_DIR = Path(__file__).resolve().parent.parent
PRESENTATION_DIR = ROOT_DIR / "presentation"
INDEX_HTML_PATH = PRESENTATION_DIR / "index.html"
DB_PATH = Path(
    os.environ.get("SRS_DB_PATH") or str(ROOT_DIR / "backend" / "data" / "companion.db")
)

PRESENTER_KEY = os.environ.get("SRS_PRESENTER_KEY", "ut-srs-2026")
MANAGER_KEY = os.environ.get("SRS_MANAGER_KEY", "ut-srs-manage-2026")
REMOTE_KEY = os.environ.get("SRS_REMOTE_KEY", "ut-srs-remote-2026")
SESSION_SECRET = os.environ.get(
    "SRS_SESSION_SECRET", f"{PRESENTER_KEY}:{MANAGER_KEY}:{REMOTE_KEY}:srs-hmac-v1"
).encode("utf-8")

AUDIENCE_COOKIE = "srs_audience_session"
MANAGER_COOKIE = "srs_manage_auth"
REMOTE_COOKIE = "srs_remote_auth"

PRESENTATION_TIMER_SECONDS = 15 * 60

STUDENT_ID_RE = re.compile(r"^\d{6,12}$")


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _b64u_decode(data: str) -> bytes:
    pad = "=" * ((4 - len(data) % 4) % 4)
    return base64.urlsafe_b64decode(data + pad)


def _sign_payload(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    body = _b64u_encode(raw)
    sig = hmac.new(SESSION_SECRET, body.encode("ascii"), hashlib.sha256).digest()
    return f"{body}.{_b64u_encode(sig)}"


def _verify_signed(token: str | None) -> dict[str, Any] | None:
    if not token or "." not in token:
        return None
    try:
        body, sig_b64 = token.split(".", 1)
        expected = hmac.new(SESSION_SECRET, body.encode("ascii"), hashlib.sha256).digest()
        provided = _b64u_decode(sig_b64)
        if not hmac.compare_digest(expected, provided):
            return None
        return json.loads(_b64u_decode(body).decode("utf-8"))
    except Exception:
        return None


def _is_https(request: Request) -> bool:
    xfp = request.headers.get("x-forwarded-proto", "").lower()
    return request.url.scheme == "https" or xfp == "https"


class _SlideHTMLParser(HTMLParser):
    """Extracts authoritative slide structural metadata and step labels from presentation/index.html."""

    def __init__(self) -> None:
        super().__init__()
        self.slides: list[dict[str, Any]] = []
        self._current: dict[str, Any] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k: (v or "") for k, v in attrs}
        classes = attr_map.get("class", "").split()

        if tag == "section" and "slide" in classes:
            speaker_raw = attr_map.get("data-speaker", "person1").lower()
            idx = len(self.slides)
            if "person2" in speaker_raw:
                short_speaker = "S. Asadi"
                speaker_key = "person2"
            elif "person3" in speaker_raw:
                short_speaker = "S. Sharifi"
                speaker_key = "person3"
            else:
                short_speaker = "A. Navidi"
                speaker_key = "person1"

            self._current = {
                "index": idx,
                "id": attr_map.get("id", f"slide-{idx + 1:02d}"),
                "slideId": attr_map.get("data-slide-id", f"SLIDE-{idx + 1:02d}"),
                "slideNum": attr_map.get("data-slide-num", str(idx + 1)),
                "speaker": speaker_key,
                "speakerShort": short_speaker,
                "speakerName": html.unescape(attr_map.get("data-speaker-name", "")),
                "timeBudget": int(attr_map.get("data-time-budget") or 90),
                "quizTrigger": attr_map.get("data-quiz-trigger", "") or None,
                "mobileSummary": html.unescape(attr_map.get("data-mobile-summary", "")),
                "mobileNotes": html.unescape(attr_map.get("data-mobile-notes", "")),
                "manimScene": attr_map.get("data-manim-scene", ""),
                "steps": [],
            }
        elif self._current is not None and tag == "div":
            if "step" in classes or "fragment" in classes:
                label = html.unescape(
                    attr_map.get("data-step-name")
                    or attr_map.get("data-video-action")
                    or ""
                )
                self._current["steps"].append(label)

    def handle_endtag(self, tag: str) -> None:
        if tag == "section" and self._current is not None:
            self.slides.append(self._current)
            self._current = None


QUIZ_DEFINITIONS: dict[str, dict[str, Any]] = {
    "QUIZ-01": {
        "id": "QUIZ-01",
        "title": "The Circular Design Dilemma",
        "question": r"If cantilever thickness $d$ is doubled, does root dynamic bending stress drop by $4\times$?",
        "options": [
            {"id": "A", "label": r"Yes — section modulus $Z \propto d^2$ cuts stress by $4\times$"},
            {"id": "B", "label": r"No — higher stiffness $k \propto d^3$ shifts $\tau_n$ and changes $\mathrm{DLF}$"},
            {"id": "C", "label": r"It increases $4\times$ because self-weight doubles"},
        ],
        "correct": "B",
        "explanation": r"Doubling $d$ multiplies stiffness $k \propto d^3$ by $8\times$, shifting $\tau_n$ and altering $\mathrm{DLF}(t_0/\tau_n)$ as well as beam self-weight.",
    },
    "QUIZ-02": {
        "id": "QUIZ-02",
        "title": "Zero Residual Condition",
        "question": r"For a rectangular shock pulse, when does residual vibration vanish ($\mathrm{DLF}_{\mathrm{res}} = 0$)?",
        "options": [
            {"id": "A", "label": r"$t_0 / \tau_n = 0.5,\; 1.5,\; 2.5,\; \dots$"},
            {"id": "B", "label": r"$t_0 / \tau_n = 1,\; 2,\; 3,\; \dots$ (integer multiples)"},
            {"id": "C", "label": r"Only in the impulsive limit ($t_0 \ll \tau_n$)"},
        ],
        "correct": "B",
        "explanation": r"Since $\mathrm{DLF}_{\mathrm{res}} = 2|\sin(\pi t_0/\tau_n)|$, residual ringdown vanishes identically at integer ratios $t_0/\tau_n = 1, 2, 3, \dots$",
    },
}

# Server-side registry for presenter-only interlude videos.
# Students never receive these via /api/slides; YouTube URLs are broadcast
# strictly while that specific video interlude is active on the presenter stage.
ADDITIONAL_VIDEOS: dict[str, dict[str, Any]] = {
    "VID-01": {
        "id": "VID-01",
        "title": "Static vs. Dynamic Load",
        "subtitle": "30 lb Static Hold vs. Dynamic Drop Impact",
        "afterSlideId": "SLIDE-03C",
        "afterSlideNum": 5,
        "speaker": "person1",
        "speakerShort": "A. Navidi",
        "youtubeUrl": "https://youtu.be/qMyw-6bDbTs",
    },
    "VID-02": {
        "id": "VID-02",
        "title": "Zero Residual Vibration",
        "subtitle": "Experimental Cancellation Demonstration",
        "afterSlideId": "SLIDE-11",
        "afterSlideNum": 14,
        "speaker": "person2",
        "speakerShort": "S. Asadi",
        "youtubeUrl": "https://youtu.be/bzNB46Av740",
    },
    "VID-03": {
        "id": "VID-03",
        "title": "SRS Construction",
        "subtitle": "SDOF Resonator Ensemble to Response Spectrum",
        "afterSlideId": "SLIDE-13",
        "afterSlideNum": 16,
        "speaker": "person2",
        "speakerShort": "S. Asadi",
        "youtubeUrl": "https://www.youtube.com/watch?v=gj3pKI37fl0",
    },
}


def load_slides() -> list[dict[str, Any]]:
    if not INDEX_HTML_PATH.exists():
        return []
    parser = _SlideHTMLParser()
    parser.feed(INDEX_HTML_PATH.read_text(encoding="utf-8"))
    slides = parser.slides
    for s in slides:
        curated = SLIDE_CONTENT.get(s["slideId"], {})
        s["headline"] = curated.get("headline") or s["mobileSummary"] or s["manimScene"]
        s["equations"] = curated.get("equations", [])
        s["takeaways"] = curated.get("takeaways", [])
        s["deepDive"] = curated.get("deepDive", "")
        s["links"] = curated.get("links", [])
        s["isClosing"] = bool(curated.get("isClosing", False))
    return slides


SLIDES = load_slides()
SLIDE_BY_ID = {s["slideId"]: s for s in SLIDES}

db = CompanionDB(DB_PATH)


class LoginPayload(BaseModel):
    mode: str = "student"
    studentId: str = ""
    fullName: str
    guestRole: str = "professor"


class TrackPayload(BaseModel):
    eventType: str
    slideIndex: int | None = None
    slideId: str | None = None
    followLive: bool = True
    label: str | None = None
    url: str | None = None


class VotePayload(BaseModel):
    option: str


class QuizPushPayload(BaseModel):
    quizId: str | None = None


class RemoteCmdPayload(BaseModel):
    cmd: str
    slideIndex: int | None = None
    quizId: str | None = None


class PresenterStatePayload(BaseModel):
    slideId: str | None = None
    slideNum: int | None = None
    fragmentIndex: int = -1
    totalFragments: int = 0
    activeVideoId: str | None = None
    videoPlaying: bool = False


class ConnectionHub:
    """In-memory WebSocket fan-out backed by SQLite persistence."""

    def __init__(self) -> None:
        # ws -> student_id | None (None = anonymous viewer before login)
        self.audience: dict[WebSocket, str | None] = {}
        self.presenters: set[WebSocket] = set()
        self.presenter_caps: dict[WebSocket, bool] = {}
        self.managers: set[WebSocket] = set()
        self.remotes: set[WebSocket] = set()

        persisted = db.load_state("hub_state", None)
        default_slide = SLIDES[0]["slideId"] if SLIDES else "SLIDE-01"
        default_frags = len(SLIDES[0]["steps"]) if SLIDES else 0

        self.state: dict[str, Any] = persisted or {
            "slideIndex": 0,
            "slideId": default_slide,
            "fragmentIndex": -1,
            "totalFragments": default_frags,
            "quizRevealed": {},
            "activeQuizOverride": None,
            "activeVideoId": None,
            "videoPlaying": False,
            "updatedAt": datetime.now(timezone.utc).isoformat(),
        }
        self.state.setdefault("quizRevealed", {})
        self.state.setdefault("activeQuizOverride", None)
        self.state.setdefault("activeVideoId", None)
        self.state.setdefault("videoPlaying", False)
        self._ensure_timer_state()

    def _ensure_timer_state(self) -> dict[str, Any]:
        timer = self.state.get("presentationTimer")
        if not isinstance(timer, dict):
            timer = {
                "durationSeconds": PRESENTATION_TIMER_SECONDS,
                "running": True,
                "startedAt": time.time(),
                "elapsedBeforePause": 0.0,
            }
            self.state["presentationTimer"] = timer
            self.persist_state()
        else:
            timer.setdefault("durationSeconds", PRESENTATION_TIMER_SECONDS)
            timer.setdefault("running", True)
            if timer.get("running") and not isinstance(timer.get("startedAt"), (int, float)):
                timer["startedAt"] = time.time()
            elif not timer.get("running"):
                timer.setdefault("startedAt", None)
            timer.setdefault("elapsedBeforePause", 0.0)
        return timer

    def timer_snapshot(self) -> dict[str, Any]:
        timer = self._ensure_timer_state()
        duration = int(timer.get("durationSeconds") or PRESENTATION_TIMER_SECONDS)
        running = bool(timer.get("running", False))
        elapsed = float(timer.get("elapsedBeforePause") or 0.0)
        now = time.time()
        started_at = timer.get("startedAt")
        if running and isinstance(started_at, (int, float)):
            elapsed += max(0.0, now - float(started_at))
        remaining = duration - elapsed
        return {
            "durationSeconds": duration,
            "remainingSeconds": round(remaining, 3),
            "elapsedSeconds": round(elapsed, 3),
            "running": running,
            "serverNow": round(now, 3),
        }

    def reset_timer(self, auto_start: bool = True) -> dict[str, Any]:
        now = time.time()
        self.state["presentationTimer"] = {
            "durationSeconds": PRESENTATION_TIMER_SECONDS,
            "running": auto_start,
            "startedAt": now if auto_start else None,
            "elapsedBeforePause": 0.0,
        }
        self.state["updatedAt"] = datetime.now(timezone.utc).isoformat()
        self.persist_state()
        return self.timer_snapshot()

    def set_timer_running(self, running: bool) -> dict[str, Any]:
        timer = self._ensure_timer_state()
        currently_running = bool(timer.get("running", False))
        now = time.time()
        if currently_running and not running:
            started_at = timer.get("startedAt")
            elapsed = float(timer.get("elapsedBeforePause") or 0.0)
            if isinstance(started_at, (int, float)):
                elapsed += max(0.0, now - float(started_at))
            timer["elapsedBeforePause"] = elapsed
            timer["startedAt"] = None
            timer["running"] = False
        elif not currently_running and running:
            timer["startedAt"] = now
            timer["running"] = True
        self.state["updatedAt"] = datetime.now(timezone.utc).isoformat()
        self.persist_state()
        return self.timer_snapshot()

    def persist_state(self) -> None:
        db.save_state("hub_state", self.state)

    def online_student_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for sid in self.audience.values():
            if sid:
                counts[sid] = counts.get(sid, 0) + 1
        return counts

    def active_audience_count(self) -> int:
        online = self.online_student_counts()
        anon = sum(1 for sid in self.audience.values() if sid is None)
        return len(online) + anon

    def quiz_snapshot(self, include_answers: bool = False) -> dict[str, Any]:
        all_votes = db.get_all_votes()
        snap: dict[str, Any] = {}
        for qid, qdef in QUIZ_DEFINITIONS.items():
            qvotes = all_votes.get(qid, {})
            tally = {opt["id"]: 0 for opt in qdef["options"]}
            for choice in qvotes.values():
                if choice in tally:
                    tally[choice] += 1
            total = sum(tally.values())
            revealed = bool(self.state["quizRevealed"].get(qid, False))
            item = {
                "id": qdef["id"],
                "title": qdef["title"],
                "question": qdef["question"],
                "options": qdef["options"],
                "counts": tally,
                "total": total,
                "revealed": revealed,
                "pushed": self.state.get("activeQuizOverride") == qid,
            }
            if include_answers or revealed:
                item["correct"] = qdef["correct"]
                item["explanation"] = qdef.get("explanation", "")
            snap[qid] = item
        return snap

    def active_video_payload(self) -> dict[str, Any] | None:
        vid_id = self.state.get("activeVideoId")
        vdef = ADDITIONAL_VIDEOS.get(vid_id) if vid_id else None
        if not vdef:
            return None
        return {
            "id": vdef["id"],
            "title": vdef["title"],
            "subtitle": vdef["subtitle"],
            "afterSlideId": vdef["afterSlideId"],
            "afterSlideNum": vdef["afterSlideNum"],
            "speaker": vdef["speaker"],
            "speakerShort": vdef["speakerShort"],
            "youtubeUrl": vdef["youtubeUrl"],
            "playing": bool(self.state.get("videoPlaying", False)),
        }

    def public_payload(self) -> dict[str, Any]:
        return {
            "type": "STATE_SYNC",
            "state": self.state,
            "timer": self.timer_snapshot(),
            "activeVideo": self.active_video_payload(),
            "quizzes": self.quiz_snapshot(include_answers=False),
            "audienceCount": self.active_audience_count(),
            "presenterConnected": len(self.presenters) > 0,
            "presenterRemoteReady": any(self.presenter_caps.get(ws, False) for ws in self.presenters),
        }

    def manager_payload(self) -> dict[str, Any]:
        online_counts = self.online_student_counts()
        roster = db.get_roster(online_counts, QUIZ_DEFINITIONS)
        events = db.get_recent_events(limit=60)
        return {
            "type": "MANAGER_SYNC",
            "state": self.state,
            "timer": self.timer_snapshot(),
            "activeVideo": self.active_video_payload(),
            "quizzes": self.quiz_snapshot(include_answers=True),
            "audienceCount": len(online_counts),
            "totalRegistered": len(roster),
            "roster": roster,
            "events": events,
        }

    def apply_video_state(self, vid_id: str | None, playing: bool) -> None:
        if vid_id and vid_id in ADDITIONAL_VIDEOS:
            self.state["activeVideoId"] = vid_id
            self.state["videoPlaying"] = bool(playing)
        else:
            self.state["activeVideoId"] = None
            self.state["videoPlaying"] = False

    def apply_slide_change(self, data: dict[str, Any]) -> None:
        idx = self.state["slideIndex"]
        slide_id = data.get("slideId")
        if slide_id and slide_id in SLIDE_BY_ID:
            idx = SLIDE_BY_ID[slide_id]["index"]
        elif isinstance(data.get("slideIndex"), int) and 0 <= data["slideIndex"] < len(SLIDES):
            idx = data["slideIndex"]
        elif isinstance(data.get("slideNum"), int):
            num = data["slideNum"]
            for s in SLIDES:
                m = re.match(r"(\d+)", str(s["slideNum"]))
                if m and int(m.group(1)) == num:
                    idx = s["index"]
                    break

        slide = SLIDES[idx] if SLIDES else None
        self.state["slideIndex"] = idx
        self.state["slideId"] = slide["slideId"] if slide else (slide_id or "SLIDE-01")
        self.state["fragmentIndex"] = int(data.get("fragmentIndex", -1))
        self.state["totalFragments"] = int(
            data.get("totalFragments", len(slide["steps"]) if slide else 0)
        )
        self.apply_video_state(data.get("activeVideoId"), bool(data.get("videoPlaying", False)))
        self.state["updatedAt"] = datetime.now(timezone.utc).isoformat()
        self.persist_state()

    async def broadcast_all(self) -> None:
        pub = self.public_payload()
        dead_aud: list[WebSocket] = []
        for ws in list(self.audience.keys()):
            try:
                await ws.send_json(pub)
            except Exception:
                dead_aud.append(ws)
        for ws in dead_aud:
            self.audience.pop(ws, None)

        dead_pres: list[WebSocket] = []
        for ws in list(self.presenters):
            try:
                await ws.send_json(pub)
            except Exception:
                dead_pres.append(ws)
        for ws in dead_pres:
            self.presenters.discard(ws)

        await self.broadcast_remotes()
        await self.broadcast_managers()

    async def broadcast_remotes(self) -> None:
        if not self.remotes:
            return
        pub = self.public_payload()
        dead: list[WebSocket] = []
        for ws in list(self.remotes):
            try:
                await ws.send_json(pub)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.remotes.discard(ws)

    async def relay_to_presenters(self, cmd_payload: dict[str, Any]) -> bool:
        if not self.presenters:
            return False
        delivered = False
        dead: list[WebSocket] = []
        for ws in list(self.presenters):
            try:
                await ws.send_json(cmd_payload)
                delivered = True
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.presenters.discard(ws)
        return delivered

    async def broadcast_managers(self) -> None:
        if not self.managers:
            return
        msg = self.manager_payload()
        dead: list[WebSocket] = []
        for ws in list(self.managers):
            try:
                await ws.send_json(msg)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.managers.discard(ws)

    async def notify_presenters_count(self) -> None:
        msg = {"type": "AUDIENCE_COUNT", "audienceCount": self.active_audience_count()}
        dead: list[WebSocket] = []
        for ws in list(self.presenters):
            try:
                await ws.send_json(msg)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.presenters.discard(ws)
        await self.broadcast_managers()

    async def disconnect_student_sockets(self, student_id: str) -> None:
        targets = [ws for ws, sid in list(self.audience.items()) if sid == student_id]
        for ws in targets:
            self.audience.pop(ws, None)
            try:
                await ws.send_json({"type": "SESSION_REVOKED"})
                await ws.close(code=4001)
            except Exception:
                pass


hub = ConnectionHub()

app = FastAPI(title="SRS Presentation Companion API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)


def _authenticate_student_token(token: str | None) -> dict[str, Any] | None:
    payload = _verify_signed(token)
    if not payload or payload.get("role") != "audience":
        return None
    sid = str(payload.get("sid") or "")
    ver = payload.get("ver")
    student = db.get_student(sid)
    if not student or int(student["session_version"]) != ver:
        return None
    return student


def _get_current_student(request: Request) -> dict[str, Any] | None:
    token = request.cookies.get(AUDIENCE_COOKIE) or request.headers.get("x-audience-token")
    return _authenticate_student_token(token)


def _is_manager_authorized(request: Request, key: str = "") -> bool:
    if key and hmac.compare_digest(key, MANAGER_KEY):
        return True
    cookie_val = request.cookies.get(MANAGER_COOKIE)
    payload = _verify_signed(cookie_val)
    return bool(payload and payload.get("role") == "manager")


def _require_manager(request: Request, key: str = "") -> None:
    if not _is_manager_authorized(request, key):
        raise HTTPException(status_code=403, detail="Manager authorization required")


def _is_remote_authorized(request: Request, key: str = "") -> bool:
    if key and hmac.compare_digest(key, REMOTE_KEY):
        return True
    cookie_val = request.cookies.get(REMOTE_COOKIE)
    payload = _verify_signed(cookie_val)
    return bool(payload and payload.get("role") == "remote")


def _require_remote(request: Request, key: str = "") -> None:
    if not _is_remote_authorized(request, key):
        raise HTTPException(status_code=403, detail="Presenter remote authorization required")


@app.get("/health")
async def health_check() -> dict[str, Any]:
    return {
        "status": "ok",
        "slidesLoaded": len(SLIDES),
        "audienceCount": hub.active_audience_count(),
        "currentSlide": hub.state["slideId"],
    }


@app.get("/api/slides")
async def get_slides() -> dict[str, Any]:
    return {"total": len(SLIDES), "slides": SLIDES}


@app.get("/api/state")
async def get_state(request: Request) -> dict[str, Any]:
    payload = hub.public_payload()
    student = _get_current_student(request)
    if student:
        sid = student["student_id"]
        payload["me"] = {
            "studentId": sid,
            "fullName": student["full_name"],
            "role": student.get("role", "student"),
            "rosterName": student.get("roster_name", ""),
            "votes": db.get_student_votes(sid),
        }
    else:
        payload["me"] = None
    return payload


@app.post("/api/audience/login")
async def audience_login(payload: LoginPayload, request: Request) -> JSONResponse:
    mode = (payload.mode or "student").strip().lower()
    name = re.sub(r"\s+", " ", (payload.fullName or "").strip())

    if len(name) < 2 or len(name) > 80:
        raise HTTPException(
            status_code=400,
            detail="Full name must be between 2 and 80 characters.",
        )

    if mode == "guest":
        guest_role = (payload.guestRole or "guest").strip().lower()
        if guest_role not in {"professor", "ta", "guest"}:
            guest_role = "guest"
        tag = {"professor": "PROF", "ta": "TA", "guest": "GUEST"}[guest_role]
        digest = hashlib.sha1(f"{guest_role}:{name.lower()}".encode("utf-8")).hexdigest()[:4].upper()
        sid = f"G-{tag}-{digest}"
        role = guest_role
        roster_name = ""
    else:
        sid = normalize_student_id(payload.studentId)
        if not STUDENT_ID_RE.match(sid):
            raise HTTPException(
                status_code=400,
                detail="Student ID must be 9 digits (numbers only).",
            )
        if sid not in STUDENT_ROSTER:
            raise HTTPException(
                status_code=403,
                detail="Student ID is not in the class roster. Professors and TAs may use Guest Mode.",
            )
        role = "student"
        roster_name = STUDENT_ROSTER[sid]

    info = db.upsert_student_login(
        student_id=sid,
        full_name=name,
        role=role,
        roster_name=roster_name,
        slide_index=hub.state["slideIndex"],
        slide_id=hub.state["slideId"],
    )
    token = _sign_payload(
        {"role": "audience", "sid": sid, "ver": info["sessionVersion"]}
    )
    votes = db.get_student_votes(sid)
    body = {
        "ok": True,
        "me": {
            "studentId": sid,
            "fullName": name,
            "role": role,
            "rosterName": roster_name,
            "votes": votes,
        },
        "token": token,
        "state": hub.state,
        "activeVideo": hub.active_video_payload(),
        "quizzes": hub.quiz_snapshot(include_answers=False),
    }
    resp = JSONResponse(content=body)
    resp.set_cookie(
        key=AUDIENCE_COOKIE,
        value=token,
        httponly=True,
        secure=_is_https(request),
        samesite="lax",
        max_age=86400,
        path="/",
    )
    await hub.broadcast_managers()
    return resp


@app.post("/api/audience/logout")
async def audience_logout(request: Request) -> JSONResponse:
    student = _get_current_student(request)
    if student:
        db.touch_student_presence(student["student_id"], "LOGOUT", "Signed out")
        await hub.broadcast_managers()
    resp = JSONResponse(content={"ok": True})
    resp.delete_cookie(AUDIENCE_COOKIE, path="/")
    return resp


@app.post("/api/audience/track")
async def audience_track(payload: TrackPayload, request: Request) -> dict[str, Any]:
    student = _get_current_student(request)
    if not student:
        raise HTTPException(status_code=401, detail="Student sign-in required")

    sid = student["student_id"]
    etype = payload.eventType
    if etype == "SLIDE_VIEW":
        idx = payload.slideIndex if payload.slideIndex is not None else hub.state["slideIndex"]
        idx = max(0, min(idx, max(0, len(SLIDES) - 1)))
        slide_id = payload.slideId or (SLIDES[idx]["slideId"] if SLIDES else "SLIDE-01")
        db.record_slide_view(sid, idx, slide_id, payload.followLive)
    elif etype == "LINK_CLICK":
        db.record_link_click(
            sid, (payload.label or "Resource")[:120], (payload.url or "")[:240]
        )
    else:
        raise HTTPException(status_code=400, detail="Unsupported tracking event")

    await hub.broadcast_managers()
    return {"ok": True}


@app.post("/api/quiz/{quiz_id}/vote")
async def submit_vote(
    quiz_id: str, payload: VotePayload, request: Request
) -> dict[str, Any]:
    student = _get_current_student(request)
    if not student:
        raise HTTPException(
            status_code=401,
            detail="Please sign in with your Student ID and Name before voting.",
        )

    if quiz_id not in QUIZ_DEFINITIONS:
        raise HTTPException(status_code=404, detail="Unknown quiz")
    if hub.state["quizRevealed"].get(quiz_id, False):
        raise HTTPException(
            status_code=409,
            detail="Answer already revealed; voting is locked for this quiz.",
        )

    valid_options = {opt["id"] for opt in QUIZ_DEFINITIONS[quiz_id]["options"]}
    if payload.option not in valid_options:
        raise HTTPException(status_code=400, detail="Invalid option")

    sid = student["student_id"]
    db.record_vote(quiz_id, sid, payload.option)
    await hub.broadcast_all()
    return {
        "ok": True,
        "quizzes": hub.quiz_snapshot(include_answers=False),
        "myVotes": db.get_student_votes(sid),
    }


@app.post("/api/presenter/state")
async def push_presenter_state(
    payload: PresenterStatePayload,
    key: str = Query(default=""),
) -> dict[str, Any]:
    if not hmac.compare_digest(key, PRESENTER_KEY):
        raise HTTPException(status_code=403, detail="Invalid presenter key")
    hub.apply_slide_change(payload.model_dump())
    await hub.broadcast_all()
    return {"ok": True, "state": hub.state, "audienceCount": hub.active_audience_count()}


# ---------------------------------------------------------------------------
# Secret Audience Manager Routes (/manage & /api/manage/*)
# ---------------------------------------------------------------------------


@app.get("/manage")
async def manage_page(request: Request, key: str = Query(default="")) -> Response:
    if key:
        if not hmac.compare_digest(key, MANAGER_KEY):
            raise HTTPException(status_code=403, detail="Invalid manager secret")
        token = _sign_payload({"role": "manager"})
        resp = RedirectResponse(url="/manage", status_code=302)
        resp.set_cookie(
            key=MANAGER_COOKIE,
            value=token,
            httponly=True,
            secure=_is_https(request),
            samesite="lax",
            max_age=86400,
            path="/",
        )
        return resp

    _require_manager(request)
    return FileResponse(PRESENTATION_DIR / "manage.html")


@app.get("/api/manage/overview")
async def manage_overview(request: Request, key: str = Query(default="")) -> dict[str, Any]:
    _require_manager(request, key)
    payload = hub.manager_payload()
    payload["slides"] = [
        {
            "index": s["index"],
            "slideId": s["slideId"],
            "slideNum": s["slideNum"],
            "speakerShort": s["speakerShort"],
            "headline": s["headline"],
            "quizTrigger": s["quizTrigger"],
        }
        for s in SLIDES
    ]
    return payload


@app.post("/api/manage/quiz/{quiz_id}/reveal")
async def manage_quiz_reveal(
    quiz_id: str, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_manager(request, key)
    if quiz_id not in QUIZ_DEFINITIONS:
        raise HTTPException(status_code=404, detail="Unknown quiz")
    hub.state["quizRevealed"][quiz_id] = not bool(
        hub.state["quizRevealed"].get(quiz_id, False)
    )
    hub.persist_state()
    await hub.broadcast_all()
    return {"ok": True, "revealed": hub.state["quizRevealed"][quiz_id]}


@app.post("/api/manage/quiz/{quiz_id}/reset")
async def manage_quiz_reset(
    quiz_id: str, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_manager(request, key)
    if quiz_id not in QUIZ_DEFINITIONS:
        raise HTTPException(status_code=404, detail="Unknown quiz")
    db.clear_quiz_votes(quiz_id)
    hub.state["quizRevealed"][quiz_id] = False
    hub.persist_state()
    await hub.broadcast_all()
    return {"ok": True}


@app.post("/api/manage/quiz/push")
async def manage_quiz_push(
    payload: QuizPushPayload, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_manager(request, key)
    qid = payload.quizId
    if qid is not None and qid not in QUIZ_DEFINITIONS:
        raise HTTPException(status_code=404, detail="Unknown quiz")
    hub.state["activeQuizOverride"] = qid
    hub.persist_state()
    await hub.broadcast_all()
    return {"ok": True, "activeQuizOverride": qid}


@app.post("/api/manage/timer/reset")
async def manage_timer_reset(request: Request, key: str = Query(default="")) -> dict[str, Any]:
    _require_manager(request, key)
    timer = hub.reset_timer(auto_start=True)
    await hub.broadcast_remotes()
    await hub.broadcast_managers()
    return {"ok": True, "timer": timer}


@app.post("/api/manage/timer/toggle")
async def manage_timer_toggle(request: Request, key: str = Query(default="")) -> dict[str, Any]:
    _require_manager(request, key)
    current = hub._ensure_timer_state()
    timer = hub.set_timer_running(not bool(current.get("running", False)))
    await hub.broadcast_remotes()
    await hub.broadcast_managers()
    return {"ok": True, "timer": timer}


@app.post("/api/manage/student/{student_id}/kick")
async def manage_kick_student(
    student_id: str, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_manager(request, key)
    ok = db.kick_student(student_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Student not found")
    await hub.disconnect_student_sockets(student_id)
    await hub.notify_presenters_count()
    return {"ok": True}


@app.delete("/api/manage/student/{student_id}")
async def manage_delete_student(
    student_id: str, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_manager(request, key)
    await hub.disconnect_student_sockets(student_id)
    ok = db.delete_student(student_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Student not found")
    await hub.broadcast_all()
    return {"ok": True}


@app.get("/api/manage/export.csv")
async def manage_export_csv(request: Request, key: str = Query(default="")) -> StreamingResponse:
    _require_manager(request, key)
    roster = db.get_roster(hub.online_student_counts(), QUIZ_DEFINITIONS)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(
        [
            "Student ID",
            "Role",
            "Entered Name",
            "Official Roster Name",
            "Online",
            "First Seen (UTC)",
            "Last Seen (UTC)",
            "Current Slide",
            "Follow Live",
            "Slides Visited",
            "Links Clicked",
            "QUIZ-01 Answer",
            "QUIZ-01 Correct",
            "QUIZ-02 Answer",
            "QUIZ-02 Correct",
            "Score",
        ]
    )
    for r in roster:
        q1 = r["votes"].get("QUIZ-01", {})
        q2 = r["votes"].get("QUIZ-02", {})
        writer.writerow(
            [
                r["studentId"],
                (r.get("role") or "student").upper(),
                r["fullName"],
                r.get("rosterName", ""),
                "Yes" if r["online"] else "No",
                r["firstSeen"],
                r["lastSeen"],
                r["lastSlideId"],
                "Yes" if r["followLive"] else "No",
                r["slidesVisitedCount"],
                r["linksClickedCount"],
                q1.get("option", ""),
                "Yes" if q1.get("correct") else ("No" if q1 else ""),
                q2.get("option", ""),
                "Yes" if q2.get("correct") else ("No" if q2 else ""),
                f"{r['score']}/{r['totalQuizzes']}",
            ]
        )
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="srs_audience_report.csv"'},
    )


# ---------------------------------------------------------------------------
# Secret Mobile Presenter Remote Control (/remote & /api/remote/*)
# ---------------------------------------------------------------------------


@app.get("/remote")
async def remote_page(request: Request, key: str = Query(default="")) -> Response:
    if key:
        if not hmac.compare_digest(key, REMOTE_KEY):
            raise HTTPException(status_code=403, detail="Invalid presenter remote secret")
        token = _sign_payload({"role": "remote"})
        resp = RedirectResponse(url="/remote", status_code=302)
        resp.set_cookie(
            key=REMOTE_COOKIE,
            value=token,
            httponly=True,
            secure=_is_https(request),
            samesite="lax",
            max_age=86400,
            path="/",
        )
        return resp

    _require_remote(request)
    return FileResponse(PRESENTATION_DIR / "remote.html")


@app.get("/api/remote/state")
async def remote_state(request: Request, key: str = Query(default="")) -> dict[str, Any]:
    _require_remote(request, key)
    payload = hub.public_payload()
    payload["interludes"] = [
        {
            "id": v["id"],
            "title": v["title"],
            "afterSlideId": v["afterSlideId"],
            "afterSlideNum": v["afterSlideNum"],
        }
        for v in ADDITIONAL_VIDEOS.values()
    ]
    return payload


@app.post("/api/remote/cmd")
async def remote_command(
    payload: RemoteCmdPayload, request: Request, key: str = Query(default="")
) -> dict[str, Any]:
    _require_remote(request, key)
    cmd = (payload.cmd or "").strip().lower()
    if cmd == "quiz_reveal" and payload.quizId in QUIZ_DEFINITIONS:
        qid = payload.quizId
        hub.state["quizRevealed"][qid] = not bool(hub.state["quizRevealed"].get(qid, False))
        hub.persist_state()
        await hub.broadcast_all()
        return {"ok": True, "delivered": True}

    if cmd not in {"next", "prev", "goto", "hud", "fullscreen", "video_toggle", "video_mute", "video_restart"}:
        raise HTTPException(status_code=400, detail="Unsupported remote command")

    delivered = await hub.relay_to_presenters(
        {"type": "REMOTE_CMD", "cmd": cmd, "slideIndex": payload.slideIndex}
    )
    return {"ok": True, "delivered": delivered}


# ---------------------------------------------------------------------------
# WebSocket Endpoint
# ---------------------------------------------------------------------------


@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    role: str = Query(default="audience"),
    key: str = Query(default=""),
    token: str = Query(default=""),
) -> None:
    is_presenter = role == "presenter"
    is_manager = role == "manager"
    is_remote = role == "remote"

    if is_presenter and not hmac.compare_digest(key, PRESENTER_KEY):
        await websocket.close(code=4003)
        return

    if is_manager:
        cookie_tok = websocket.cookies.get(MANAGER_COOKIE)
        cookie_payload = _verify_signed(cookie_tok)
        key_ok = bool(key and hmac.compare_digest(key, MANAGER_KEY))
        cookie_ok = bool(cookie_payload and cookie_payload.get("role") == "manager")
        if not (key_ok or cookie_ok):
            await websocket.close(code=4003)
            return

    if is_remote:
        cookie_tok = websocket.cookies.get(REMOTE_COOKIE)
        cookie_payload = _verify_signed(cookie_tok)
        key_ok = bool(key and hmac.compare_digest(key, REMOTE_KEY))
        cookie_ok = bool(cookie_payload and cookie_payload.get("role") == "remote")
        if not (key_ok or cookie_ok):
            await websocket.close(code=4003)
            return

    student_id: str | None = None
    if not is_presenter and not is_manager and not is_remote:
        raw_tok = websocket.cookies.get(AUDIENCE_COOKIE) or token
        student = _authenticate_student_token(raw_tok)
        if student:
            student_id = student["student_id"]

    await websocket.accept()

    if is_presenter:
        hub.presenters.add(websocket)
        hub.presenter_caps[websocket] = False
        await websocket.send_json(hub.public_payload())
        await hub.broadcast_remotes()
    elif is_manager:
        hub.managers.add(websocket)
        await websocket.send_json(hub.manager_payload())
    elif is_remote:
        hub.remotes.add(websocket)
        await websocket.send_json(hub.public_payload())
    else:
        hub.audience[websocket] = student_id
        if student_id:
            db.touch_student_presence(student_id, "WS_CONNECT", "Connected live")
        await hub.notify_presenters_count()
        await websocket.send_json(hub.public_payload())

    try:
        while True:
            msg = await websocket.receive_json()
            mtype = msg.get("type")
            if mtype == "PING":
                if student_id:
                    db.touch_student_presence(student_id)
                pong: dict[str, Any] = {
                    "type": "PONG",
                    "audienceCount": hub.active_audience_count(),
                }
                if is_remote or is_manager:
                    pong["timer"] = hub.timer_snapshot()
                await websocket.send_json(pong)
            elif is_presenter and mtype == "PRESENTER_HELLO":
                hub.presenter_caps[websocket] = bool(msg.get("remoteCapable", False))
                await hub.broadcast_remotes()
            elif is_presenter and mtype == "SLIDE_CHANGE":
                hub.apply_slide_change(msg.get("data") or {})
                await hub.broadcast_all()
            elif is_presenter and mtype == "VIDEO_STATE":
                hub.apply_video_state(msg.get("activeVideoId"), bool(msg.get("videoPlaying", False)))
                hub.state["updatedAt"] = datetime.now(timezone.utc).isoformat()
                hub.persist_state()
                await hub.broadcast_all()
            elif is_remote and mtype == "REMOTE_CMD":
                cmd = str(msg.get("cmd") or "").lower()
                if cmd in {"next", "prev", "goto", "hud", "fullscreen", "video_toggle", "video_mute", "video_restart"}:
                    delivered = await hub.relay_to_presenters(
                        {
                            "type": "REMOTE_CMD",
                            "cmd": cmd,
                            "slideIndex": msg.get("slideIndex"),
                        }
                    )
                    await websocket.send_json(
                        {"type": "REMOTE_ACK", "cmd": cmd, "delivered": delivered}
                    )
            elif (is_presenter or is_manager or is_remote) and mtype == "QUIZ_REVEAL":
                qid = msg.get("quizId")
                if qid in QUIZ_DEFINITIONS:
                    hub.state["quizRevealed"][qid] = not bool(
                        hub.state["quizRevealed"].get(qid, False)
                    )
                    hub.persist_state()
                    await hub.broadcast_all()
            elif (is_presenter or is_manager) and mtype == "QUIZ_RESET":
                qid = msg.get("quizId")
                if qid in QUIZ_DEFINITIONS:
                    db.clear_quiz_votes(qid)
                    hub.state["quizRevealed"][qid] = False
                    hub.persist_state()
                    await hub.broadcast_all()
            elif is_manager and mtype == "QUIZ_PUSH":
                qid = msg.get("quizId")
                if qid is None or qid in QUIZ_DEFINITIONS:
                    hub.state["activeQuizOverride"] = qid
                    hub.persist_state()
                    await hub.broadcast_all()
            elif is_manager and mtype == "TIMER_RESET":
                hub.reset_timer(auto_start=True)
                await hub.broadcast_remotes()
                await hub.broadcast_managers()
            elif is_manager and mtype == "TIMER_TOGGLE":
                current = hub._ensure_timer_state()
                hub.set_timer_running(not bool(current.get("running", False)))
                await hub.broadcast_remotes()
                await hub.broadcast_managers()
            elif not is_presenter and not is_manager and not is_remote and student_id:
                if mtype == "SLIDE_VIEW":
                    idx = int(msg.get("slideIndex", 0))
                    idx = max(0, min(idx, max(0, len(SLIDES) - 1)))
                    slide_id = SLIDES[idx]["slideId"] if SLIDES else "SLIDE-01"
                    follow = bool(msg.get("followLive", True))
                    db.record_slide_view(student_id, idx, slide_id, follow)
                    await hub.broadcast_managers()
                elif mtype == "LINK_CLICK":
                    db.record_link_click(
                        student_id,
                        str(msg.get("label") or "Resource")[:120],
                        str(msg.get("url") or "")[:240],
                    )
                    await hub.broadcast_managers()
    except WebSocketDisconnect:
        pass
    finally:
        was_presenter = websocket in hub.presenters
        hub.presenters.discard(websocket)
        hub.presenter_caps.pop(websocket, None)
        hub.managers.discard(websocket)
        hub.remotes.discard(websocket)
        if was_presenter:
            await hub.broadcast_remotes()
        if websocket in hub.audience:
            sid = hub.audience.pop(websocket, None)
            if sid:
                db.touch_student_presence(sid)
            await hub.notify_presenters_count()


@app.get("/explorer")
async def explorer_page() -> FileResponse:
    return FileResponse(PRESENTATION_DIR / "explorer.html")


@app.get("/mobile")
@app.get("/m")
@app.get("/companion")
async def mobile_alias() -> FileResponse:
    return FileResponse(PRESENTATION_DIR / "mobile.html")


@app.get("/")
async def root_redirect(request: Request) -> RedirectResponse:
    target = f"/index.html?{request.url.query}" if request.url.query else "/index.html"
    return RedirectResponse(url=target)


if PRESENTATION_DIR.exists():
    app.mount("/", StaticFiles(directory=str(PRESENTATION_DIR), html=True), name="static")
