"""Durable notification outbox; letter content never leaves the mail API."""
import asyncio
from contextlib import suppress
import logging
import threading
import time
from datetime import timedelta

log = logging.getLogger(__name__)


def firebase_sender(path, db=None):
    if not path.is_file():
        return None
    import firebase_admin
    from firebase_admin import credentials, messaging
    from firebase_admin.exceptions import FirebaseError

    app = firebase_admin.initialize_app(credentials.Certificate(str(path)), {"httpTimeout": 10}, name="letter-push")

    def send(token, identifier):
        sender_name = "một người bạn"
        if db is not None:
            with db() as connection:
                sender = connection.execute("SELECT u.name FROM letters l JOIN users u ON u.id=l.sender WHERE l.id=?", (identifier,)).fetchone()
            if sender and sender["name"].strip():
                sender_name = " ".join(sender["name"].split())
        title = "bạn có thư mới từ " + sender_name
        body = "một lá thư mới đang chờ được mở từ hộp thư của bạn."
        try:
            messaging.send(messaging.Message(
                token=token, data={"letterId": identifier, "senderName": sender_name},
                notification=messaging.Notification(title=title, body=body),
                android=messaging.AndroidConfig(priority="high", ttl=timedelta(days=1),
                    notification=messaging.AndroidNotification(channel_id="incoming_letters", icon="ic_notification", tag=identifier, default_sound=True)),
            ), app=app)
        except messaging.UnregisteredError:
            return False
        except FirebaseError:
            raise RuntimeError("FCM delivery failed") from None
        return True

    send.close = lambda: firebase_admin.delete_app(app)
    return send


class PushDispatcher:
    def __init__(self, db, sender):
        self.db, self.sender = db, sender
        self.lock = threading.Lock()
        self.stop = asyncio.Event()

    def drain(self):
        if not self.sender or not self.lock.acquire(blocking=False):
            return
        try:
            now = int(time.time())
            with self.db() as c:
                c.execute("BEGIN IMMEDIATE")
                c.execute("DELETE FROM push_outbox WHERE created_at<? OR attempts>=8 OR NOT EXISTS (SELECT 1 FROM mailbox m WHERE m.letter_id=push_outbox.letter_id AND m.user_id=push_outbox.user_id AND m.folder='received' AND m.deleted=0 AND m.is_read=0)", (now-86400,))
                rows = c.execute("SELECT * FROM push_outbox WHERE next_try<=? LIMIT 20", (now,)).fetchall()
                for row in rows:
                    c.execute("UPDATE push_outbox SET next_try=?,attempts=attempts+1 WHERE letter_id=? AND token=?", (now+300, row['letter_id'], row['token']))
            for row in rows:
                try:
                    valid = self.sender(row['token'], row['letter_id'])
                except Exception:
                    # Never log tokens, device keys or provider responses.
                    log.warning("Notification delivery deferred")
                    with self.db() as c:
                        c.execute("UPDATE push_outbox SET next_try=? WHERE letter_id=? AND token=?", (now+min(3600, 15*2**row['attempts']), row['letter_id'], row['token']))
                    continue
                with self.db() as c:
                    if not valid:
                        c.execute("DELETE FROM push_devices WHERE token=?", (row['token'],))
                    else:
                        c.execute("DELETE FROM push_outbox WHERE letter_id=? AND token=?", (row['letter_id'], row['token']))
        finally:
            self.lock.release()

    async def run(self):
        while not self.stop.is_set():
            await asyncio.to_thread(self.drain)
            with suppress(asyncio.TimeoutError):
                await asyncio.wait_for(self.stop.wait(), timeout=2)
