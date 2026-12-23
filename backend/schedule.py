"""Persisted scheduled letters are delivered even while the sender's app is closed."""
import asyncio
from contextlib import suppress
import logging
import time

log = logging.getLogger(__name__)


class ScheduledDelivery:
    def __init__(self, db):
        self.db = db
        self.stop = asyncio.Event()

    def deliver_due(self):
        now = int(time.time()*1000)
        with self.db() as connection:
            connection.execute('BEGIN IMMEDIATE')
            letters = connection.execute('SELECT id,recipient FROM letters WHERE scheduled_at IS NOT NULL AND scheduled_at<=? ORDER BY scheduled_at LIMIT 100', (now,)).fetchall()
            for letter in letters:
                connection.execute("INSERT OR IGNORE INTO mailbox(user_id,letter_id,folder) VALUES (?,?,'received')", (letter['recipient'], letter['id']))
                connection.execute('INSERT OR IGNORE INTO push_outbox(letter_id,token,user_id,created_at) SELECT ?,token,user_id,? FROM push_devices WHERE user_id=?', (letter['id'], now//1000, letter['recipient']))
                connection.execute('UPDATE letters SET scheduled_at=NULL,created_at=? WHERE id=?', (now, letter['id']))

    async def run(self):
        while not self.stop.is_set():
            try:
                await asyncio.to_thread(self.deliver_due)
            except Exception:
                log.warning('Scheduled delivery deferred')
            with suppress(asyncio.TimeoutError):
                await asyncio.wait_for(self.stop.wait(), timeout=2)
