"""Letter Together API. Device credentials authenticate ownership without a login UI."""
from contextlib import asynccontextmanager, contextmanager
import asyncio
from datetime import datetime, timezone, timedelta
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
import unicodedata
import uuid

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, field_validator
from backend.push import PushDispatcher, firebase_sender
from backend.schedule import ScheduledDelivery

ROOT = Path(__file__).resolve().parents[1]
FONTS = {"Mali", "Nunito", "Patrick", "Dancing", "Itim", "Pangolin", "Sriracha"}
PAPERS = {"#fffcf5", "#f4dfdc", "#e3e9dd", "#e0eaf0", "#eae1ec", "grid", "noel"}
ENVELOPES = {"rose", "cream", "sage", "kraft", "stripe", "rough", "noel"}
WAXES = {"#965363", "#9e4940", "#c39351", "#6e8467", "#63818e", "#8b7595", "#dad0b9", "#4a4b47"}
VIETNAM = timezone(timedelta(hours=7))


def search_key(value):
    return "".join(c for c in unicodedata.normalize("NFD", value.casefold().replace("đ", "d")) if unicodedata.category(c) != "Mn")


def clean_name(value):
    value = unicodedata.normalize("NFC", value.strip())
    if not value or any(unicodedata.category(c).startswith("C") for c in value):
        raise ValueError("Tên không được để trống hoặc chứa ký tự điều khiển.")
    return value


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Registration(Model):
    name: str = Field(min_length=1, max_length=40)
    _name = field_validator("name")(clean_name)


class ProfilePatch(Model):
    name: str | None = Field(default=None, min_length=1, max_length=40)
    username: str | None = Field(default=None, min_length=1, max_length=24)
    avatar: str | None = Field(default=None, max_length=250_000)

    @field_validator("name")
    @classmethod
    def name_valid(cls, value):
        return clean_name(value) if value is not None else value

    @field_validator("username")
    @classmethod
    def username_valid(cls, value):
        if value is None:
            return value
        value = unicodedata.normalize("NFC", value).casefold()
        if not all(c.isalnum() or c in "_.-" for c in value):
            raise ValueError("ID chỉ gồm chữ, số, dấu chấm, gạch ngang hoặc gạch dưới.")
        return value

    @field_validator("avatar")
    @classmethod
    def avatar_valid(cls, value):
        if value and not re.fullmatch(r"data:image/(?:webp|png|jpeg);base64,[A-Za-z0-9+/=]+", value):
            raise ValueError("Ảnh đại diện không hợp lệ.")
        return value


class Style(Model):
    font: str = "Mali"
    size: int = 23
    paper: str = "#fffcf5"

    @field_validator("font")
    @classmethod
    def font_valid(cls, value):
        if value not in FONTS:
            raise ValueError("Font không hợp lệ.")
        return value

    @field_validator("size")
    @classmethod
    def size_valid(cls, value):
        if value not in {18, 20, 23, 26, 30}:
            raise ValueError("Cỡ chữ không hợp lệ.")
        return value

    @field_validator("paper")
    @classmethod
    def paper_valid(cls, value):
        if value not in PAPERS:
            raise ValueError("Màu giấy không hợp lệ.")
        return value


class LetterInput(Model):
    clientId: str = Field(min_length=16, max_length=80, pattern=r"^[A-Za-z0-9_-]+$")
    toId: str = Field(min_length=1, max_length=24)
    subject: str = Field(min_length=1, max_length=120)
    body: str = Field(min_length=1, max_length=50_000)
    style: Style = Field(default_factory=Style)
    envelopeId: str
    waxColor: str
    scheduledAt: int | None = Field(default=None, ge=1, le=253402300799000)

    @field_validator("subject", "body")
    @classmethod
    def not_blank(cls, value):
        if not value.strip():
            raise ValueError("Thư cần có tiêu đề và nội dung.")
        return value

    @field_validator("envelopeId")
    @classmethod
    def envelope_valid(cls, value):
        if value not in ENVELOPES:
            raise ValueError("Phong bì không hợp lệ.")
        return value

    @field_validator("waxColor")
    @classmethod
    def wax_valid(cls, value):
        if value not in WAXES:
            raise ValueError("Màu sáp không hợp lệ.")
        return value


class StatePatch(Model):
    read: bool | None = None
    favorite: bool | None = None


SCHEMA = """
PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS users (
 id TEXT PRIMARY KEY, credential_hash TEXT NOT NULL UNIQUE,
 username TEXT NOT NULL UNIQUE, name TEXT NOT NULL, avatar TEXT NOT NULL DEFAULT '',
 search_key TEXT NOT NULL, created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS letters (
 seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL,
 sender TEXT NOT NULL REFERENCES users(id), recipient TEXT NOT NULL REFERENCES users(id),
 client_id TEXT NOT NULL, payload_hash TEXT NOT NULL,
 subject TEXT NOT NULL, body TEXT NOT NULL, style TEXT NOT NULL,
 envelope_id TEXT NOT NULL, wax_color TEXT NOT NULL, created_at INTEGER NOT NULL,
 UNIQUE(sender,client_id)
);
CREATE TABLE IF NOT EXISTS mailbox (
 user_id TEXT NOT NULL REFERENCES users(id), letter_id TEXT NOT NULL REFERENCES letters(id),
 folder TEXT NOT NULL CHECK(folder IN ('received','sent')),
 is_read INTEGER NOT NULL DEFAULT 0, favorite INTEGER NOT NULL DEFAULT 0,
 deleted INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(user_id,letter_id,folder)
);
CREATE INDEX IF NOT EXISTS mailbox_user ON mailbox(user_id,folder,deleted);
CREATE INDEX IF NOT EXISTS mailbox_letter ON mailbox(letter_id);
CREATE TABLE IF NOT EXISTS send_receipts (
 sender TEXT NOT NULL REFERENCES users(id), client_id TEXT NOT NULL,
 payload_hash TEXT NOT NULL, letter_id TEXT NOT NULL,
 PRIMARY KEY(sender,client_id)
);
CREATE TABLE IF NOT EXISTS rate_limits (key TEXT PRIMARY KEY, started INTEGER NOT NULL, count INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS push_devices (
 token TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 updated_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS push_outbox (
 letter_id TEXT NOT NULL REFERENCES letters(id) ON DELETE CASCADE,
 token TEXT NOT NULL REFERENCES push_devices(token) ON DELETE CASCADE,
 user_id TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
 created_at INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, next_try INTEGER NOT NULL DEFAULT 0,
 PRIMARY KEY(letter_id,token)
);
PRAGMA user_version=5;
"""


def create_app(db_path=None, web_dir=None):
    db_path = Path(db_path or os.environ.get("LETTER_DB", ROOT / ".local-data" / "letters.sqlite3"))
    web_dir = Path(web_dir or os.environ.get("LETTER_WEB", ROOT / "prototype"))

    @contextmanager
    def db():
        connection = sqlite3.connect(db_path, timeout=20)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def initialize():
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with db() as connection:
            connection.executescript(SCHEMA)
            columns = {row[1] for row in connection.execute('PRAGMA table_info(letters)')}
            if 'scheduled_at' not in columns:
                connection.execute('ALTER TABLE letters ADD COLUMN scheduled_at INTEGER')
            if 'music' in columns:
                # Leave the nullable legacy column for safe rollback; remove its attachment data.
                connection.execute('UPDATE letters SET music=NULL WHERE music IS NOT NULL')
            connection.execute('CREATE INDEX IF NOT EXISTS letters_scheduled ON letters(scheduled_at) WHERE scheduled_at IS NOT NULL')
            connection.execute("DELETE FROM mailbox WHERE deleted=1")
            purge_unowned_letters(connection)

    def purge_unowned_letters(connection):
        # Keep only a send receipt for retry protection, never the deleted content.
        orphaned = "NOT EXISTS (SELECT 1 FROM mailbox m WHERE m.letter_id=letters.id)"
        connection.execute("INSERT OR IGNORE INTO send_receipts SELECT sender,client_id,payload_hash,id FROM letters WHERE " + orphaned)
        connection.execute("DELETE FROM letters WHERE " + orphaned)

    @asynccontextmanager
    async def lifespan(app):
        initialize()
        sender = firebase_sender(Path(os.environ.get("LETTER_FIREBASE_CREDENTIALS", db_path.parent / 'firebase-service-account.json')), db)
        app.state.push = PushDispatcher(db, sender)
        task = asyncio.create_task(app.state.push.run()) if sender else None
        app.state.scheduled = ScheduledDelivery(db)
        delivery_task = asyncio.create_task(app.state.scheduled.run())
        try:
            yield
        finally:
            app.state.push.stop.set()
            app.state.scheduled.stop.set()
            await delivery_task
            if task:
                await task
            if sender:
                sender.close()

    app = FastAPI(title="Letter Together", version="0.1.0", lifespan=lifespan)
    app.state.self_send_admin_ids = {str(uuid.UUID(value.strip())) for value in os.environ.get("LETTER_SELF_SEND_ADMIN_IDS", "").split(",") if value.strip()}
    app.add_middleware(CORSMiddleware, allow_origins=["https://appassets.androidplatform.net", "http://localhost:8080", "http://127.0.0.1:8080"], allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type", "X-Device-Key"])

    @app.middleware("http")
    async def limits_and_headers(request, call_next):
        # Limit streamed bodies too, rather than trusting Content-Length alone.
        if request.method in {"POST", "PATCH", "PUT", "DELETE"}:
            chunks, size = [], 0
            async for chunk in request.stream():
                size += len(chunk)
                if size > 350_000:
                    return Response(status_code=413)
                chunks.append(chunk)
            request._body = b"".join(chunks)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    def credential(x_device_key: str = Header(default="")):
        if not re.fullmatch(r"[A-Za-z0-9_-]{43,128}", x_device_key):
            raise HTTPException(401, "Thiếu mã thiết bị hợp lệ.")
        return hashlib.sha256(x_device_key.encode()).hexdigest()

    def owner(digest=Depends(credential)):
        with db() as connection:
            row = connection.execute("SELECT * FROM users WHERE credential_hash=?", (digest,)).fetchone()
        if not row:
            raise HTTPException(401, "Thiết bị chưa được đăng ký.")
        return dict(row)

    def public_user(row, avatar=True):
        result = {key: row[key] for key in ("id", "username", "name")}
        if avatar:
            result["avatar"] = row["avatar"]
            result["canSelfSend"] = row["id"] in app.state.self_send_admin_ids
        return result

    def throttle(connection, key, limit, seconds):
        now = int(time.time())
        connection.execute("INSERT INTO rate_limits VALUES (?,?,1) ON CONFLICT(key) DO UPDATE SET count=CASE WHEN ?-started>=? THEN 1 ELSE count+1 END, started=CASE WHEN ?-started>=? THEN ? ELSE started END", (key, now, now, seconds, now, seconds, now))
        count = connection.execute("SELECT count FROM rate_limits WHERE key=?", (key,)).fetchone()[0]
        if count > limit:
            raise HTTPException(429, "Bạn thao tác hơi nhanh. Thử lại sau nhé.")

    def letter_json(row):
        return {"id": row["id"], "fromId": row["from_username"], "fromName": row["from_name"], "toId": row["to_username"], "toName": row["to_name"], "subject": row["subject"], "body": row["body"], "date": datetime.fromtimestamp(row["created_at"] / 1000, VIETNAM).strftime("%d.%m.%Y"), "createdAt": row["created_at"], "style": json.loads(row["style"]), "envelopeId": row["envelope_id"], "waxColor": row["wax_color"], "scheduledAt": row["scheduled_at"], "read": bool(row["is_read"]), "favorite": bool(row["favorite"]), "remote": True}

    select_letter = """SELECT l.*,s.username AS from_username,s.name AS from_name,r.username AS to_username,r.name AS to_name,m.is_read,m.favorite FROM mailbox m JOIN letters l ON l.id=m.letter_id JOIN users s ON s.id=l.sender JOIN users r ON r.id=l.recipient WHERE m.user_id=? AND m.folder=? AND m.deleted=0"""

    @app.get("/api/health")
    def health():
        with db() as connection:
            connection.execute("SELECT 1 FROM users LIMIT 1").fetchone()
        return {"ok": True, "version": "0.1.0", "release": os.environ.get("LETTER_RELEASE", "development")}

    @app.post("/api/devices")
    def register(body: Registration, request: Request, digest=Depends(credential)):
        with db() as connection:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute("SELECT * FROM users WHERE credential_hash=?", (digest,)).fetchone()
            if existing:
                return public_user(existing)
            throttle(connection, "register:" + (request.client.host if request.client else "unknown"), 100, 3600)
            identifier = str(uuid.uuid4())
            stem = re.sub(r"[^a-z0-9]", "", search_key(body.name))[:14] or "ban"
            username = stem + "-" + secrets.token_hex(4)
            connection.execute("INSERT INTO users(id,credential_hash,username,name,search_key,created_at) VALUES (?,?,?,?,?,?)", (identifier, digest, username, body.name, search_key(username + " " + body.name), int(time.time()*1000)))
            return public_user({"id": identifier, "username": username, "name": body.name, "avatar": ""})

    @app.get("/api/me")
    def me(user=Depends(owner)):
        return public_user(user)

    @app.patch("/api/me")
    def update_me(body: ProfilePatch, user=Depends(owner)):
        values = body.model_dump(exclude_none=True)
        updated = {**user, **values}
        try:
            with db() as connection:
                connection.execute("UPDATE users SET username=?,name=?,avatar=?,search_key=? WHERE id=?", (updated["username"], updated["name"], updated["avatar"], search_key(updated["username"] + " " + updated["name"]), user["id"]))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "ID này đã có người dùng. Chọn ID khác nhé.")
        return public_user(updated)

    @app.get("/api/users")
    def users(q: str = Query(default="", max_length=80), user=Depends(owner)):
        key = search_key(q.strip().lstrip("@"))
        if not key:
            return [public_user(user, False)] if user["id"] in app.state.self_send_admin_ids else []
        # Escape LIKE wildcards so IDs containing '_' do not enumerate all users.
        escaped = key.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        with db() as connection:
            rows = connection.execute("SELECT * FROM users WHERE search_key LIKE ? ESCAPE '\\' AND (id<>? OR ?) ORDER BY CASE WHEN id=? THEN 0 ELSE 1 END,name,id LIMIT 8", ("%" + escaped + "%", user["id"], user["id"] in app.state.self_send_admin_ids, user["id"])).fetchall()
        return [public_user(row, False) for row in rows]

    @app.post("/api/letters")
    def send(body: LetterInput, user=Depends(owner)):
        serialized = body.model_dump_json(exclude={'scheduledAt'} if body.scheduledAt is None else set())
        digest = hashlib.sha256(serialized.encode()).hexdigest()
        with db() as connection:
            connection.execute("BEGIN IMMEDIATE")
            existing = connection.execute("SELECT * FROM letters WHERE sender=? AND client_id=?", (user["id"], body.clientId)).fetchone()
            if not existing:
                existing = connection.execute("SELECT letter_id AS id,payload_hash FROM send_receipts WHERE sender=? AND client_id=?", (user["id"], body.clientId)).fetchone()
            if existing:
                if existing["payload_hash"] != digest:
                    raise HTTPException(409, "Mã gửi đã được dùng cho nội dung khác.")
                return {"id": existing["id"]}
            recipient = connection.execute("SELECT id FROM users WHERE username=?", (unicodedata.normalize("NFC", body.toId).casefold(),)).fetchone()
            if not recipient:
                raise HTTPException(404, "Không tìm thấy người nhận.")
            if recipient["id"] == user["id"] and user["id"] not in app.state.self_send_admin_ids:
                raise HTTPException(403, "Bạn chỉ có thể gửi thư cho người khác.")
            now = int(time.time()*1000)
            if body.scheduledAt is not None and body.scheduledAt <= now:
                raise HTTPException(422, "Chọn thời gian gửi trong tương lai.")
            throttle(connection, "send:" + user["id"], 30, 60)
            identifier = "remote-" + str(uuid.uuid4())
            connection.execute("INSERT INTO letters(id,sender,recipient,client_id,payload_hash,subject,body,style,envelope_id,wax_color,created_at) VALUES (?,?,?,?,?,?,?,?,?,?,?)", (identifier, user["id"], recipient["id"], body.clientId, digest, body.subject, body.body, body.style.model_dump_json(), body.envelopeId, body.waxColor, int(time.time()*1000)))
            if body.scheduledAt is not None:
                connection.execute('UPDATE letters SET scheduled_at=? WHERE id=?', (body.scheduledAt, identifier))
            connection.execute("INSERT INTO mailbox(user_id,letter_id,folder,is_read) VALUES (?,?, 'sent',1)", (user["id"], identifier))
            if body.scheduledAt is None:
                connection.execute("INSERT INTO mailbox(user_id,letter_id,folder) VALUES (?,?, 'received')", (recipient["id"], identifier))
                connection.execute("INSERT INTO push_outbox(letter_id,token,user_id,created_at) SELECT ?,token,user_id,? FROM push_devices WHERE user_id=?", (identifier, int(time.time()), recipient['id']))
            return {"id": identifier}

    class PushDeviceInput(BaseModel):
        token: str = Field(min_length=20, max_length=4096, pattern=r"^[A-Za-z0-9_:\-]+$")

    @app.post("/api/push/devices")
    def register_push(body: PushDeviceInput, user=Depends(owner)):
        with db() as connection:
            # A token cannot retain queued mail from a previous device identity.
            connection.execute("DELETE FROM push_outbox WHERE token=? AND user_id<>?", (body.token, user['id']))
            connection.execute("DELETE FROM push_devices WHERE user_id=? AND token<>?", (user['id'], body.token))
            connection.execute("INSERT INTO push_devices VALUES (?,?,?) ON CONFLICT(token) DO UPDATE SET user_id=excluded.user_id,updated_at=excluded.updated_at", (body.token, user['id'], int(time.time())))
        return {"ok": True}

    @app.delete("/api/push/devices")
    def unregister_push(body: PushDeviceInput, user=Depends(owner)):
        with db() as connection:
            connection.execute("DELETE FROM push_devices WHERE token=? AND user_id=?", (body.token, user['id']))
        return {"ok": True}

    @app.get("/api/letters")
    def letters(folder: str = Query(pattern="^(received|sent)$"), offset: int = Query(default=0, ge=0), limit: int = Query(default=100, ge=1, le=200), user=Depends(owner)):
        with db() as connection:
            rows = connection.execute(select_letter + " ORDER BY l.seq DESC LIMIT ? OFFSET ?", (user["id"], folder, limit+1, offset)).fetchall()
        return {"items": [letter_json(row) for row in rows[:limit]], "hasMore": len(rows) > limit}

    @app.patch("/api/letters/{identifier}")
    def update_letter(identifier: str, body: StatePatch, folder: str = Query(pattern="^(received|sent)$"), user=Depends(owner)):
        if folder != "received" and body.favorite is not None:
            raise HTTPException(422, "Chỉ ghim thư nhận.")
        with db() as connection:
            row = connection.execute("SELECT 1 FROM mailbox WHERE user_id=? AND letter_id=? AND folder=? AND deleted=0", (user["id"], identifier, folder)).fetchone()
            if not row:
                raise HTTPException(404, "Không tìm thấy thư.")
            for key, value in body.model_dump(exclude_none=True).items():
                column = {"read": "is_read", "favorite": "favorite"}[key]
                connection.execute(f"UPDATE mailbox SET {column}=? WHERE user_id=? AND letter_id=? AND folder=?", (int(value), user["id"], identifier, folder))
        return {"ok": True}

    @app.delete("/api/letters/{identifier}")
    def delete_letter(identifier: str, folder: str = Query(pattern="^(received|sent)$"), user=Depends(owner)):
        with db() as connection:
            connection.execute("BEGIN IMMEDIATE")
            letter = connection.execute("SELECT sender,recipient FROM letters WHERE id=?", (identifier,)).fetchone()
            if letter and letter["sender" if folder == "sent" else "recipient"] != user["id"]:
                raise HTTPException(404, "Không tìm thấy thư.")
            connection.execute("DELETE FROM mailbox WHERE user_id=? AND letter_id=? AND folder=?", (user["id"], identifier, folder))
            purge_unowned_letters(connection)
        return {"ok": True}

    @app.get("/runtime-config.js")
    def config(request: Request):
        base = os.environ.get("LETTER_PUBLIC_URL", str(request.base_url).rstrip("/"))
        payload = {"mode": "online", "apiBase": base + "/api", "appVersion": "0.1.0", "updatesUrl": base + "/updates/manifest.json"}
        return Response("window.LETTER_CONFIG=" + json.dumps(payload) + ";", media_type="application/javascript", headers={"Cache-Control": "no-store"})

    @app.get("/")
    def home():
        return FileResponse(web_dir / "index.html", headers={"Cache-Control": "no-cache"})

    for folder in ("fonts", "assets"):
        if (web_dir / folder).is_dir():
            app.mount("/"+folder, StaticFiles(directory=web_dir/folder), name=folder)

    @app.get("/online.js")
    def online_client():
        return FileResponse(web_dir / "online.js", headers={"Cache-Control": "no-cache"})

    updates = Path(os.environ.get("LETTER_UPDATES", db_path.parent / "updates"))
    updates.mkdir(parents=True, exist_ok=True)
    app.mount("/updates", StaticFiles(directory=updates), name="updates")
    app.state.initialize = initialize
    return app


app = create_app()
