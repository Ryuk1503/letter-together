import sqlite3
from contextlib import closing
from fastapi.testclient import TestClient
from backend.app import create_app
from backend.push import firebase_sender
from test_api import device, letter, mailbox

TOKEN = 'firebase-token-test:' + 'a' * 80


def test_firebase_payload_is_generic_and_android_can_encode_it(tmp_path, monkeypatch):
    import firebase_admin
    from firebase_admin import credentials, messaging
    path = tmp_path / 'service-account.json'
    path.write_text('{}')
    monkeypatch.setattr(credentials, 'Certificate', lambda path: object())
    monkeypatch.setattr(firebase_admin, 'initialize_app', lambda *args, **kwargs: object())
    captured = []
    monkeypatch.setattr(messaging, 'send', lambda message, **kwargs: captured.append(messaging._MessagingService.encode_message(message)))
    send = firebase_sender(path)
    assert send(TOKEN, 'remote-test')
    message = captured[0]
    assert message['data'] == {'letterId': 'remote-test'}
    assert message['android']['notification']['channel_id'] == 'incoming_letters'
    assert message['android']['notification']['tag'] == 'remote-test'
    assert message['android']['ttl'] == '86400s'
    assert 'subject' not in message['data'] and 'body' not in message['data']


def test_push_only_after_send_to_recipient_and_retry_idempotent(tmp_path):
    path = tmp_path / 'push.sqlite3'
    with TestClient(create_app(path)) as client:
        a, alice = device(client, 'An')
        b, bob = device(client, 'Bình')
        assert client.post('/api/push/devices', json={'token': TOKEN}).status_code == 401
        assert client.post('/api/push/devices', headers=b, json={'token': TOKEN}).status_code == 200
        payload = letter(bob['username'])
        identifier = client.post('/api/letters', headers=a, json=payload).json()['id']
        assert client.post('/api/letters', headers=a, json=payload).json()['id'] == identifier
        delivered = []
        client.app.state.push.sender = lambda token, ident: delivered.append((token, ident)) or True
        client.app.state.push.drain()
        client.app.state.push.drain()
        assert delivered == [(TOKEN, identifier)]
        assert len(mailbox(client, b, 'received')) == 1
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT count(*) FROM push_outbox').fetchone()[0] == 0


def test_read_deleted_and_disabled_devices_do_not_notify(tmp_path):
    path = tmp_path / 'push.sqlite3'
    with TestClient(create_app(path)) as client:
        a, alice = device(client, 'An')
        b, bob = device(client, 'Bình')
        client.post('/api/push/devices', headers=b, json={'token': TOKEN})
        ids = [client.post('/api/letters', headers=a, json=letter(bob['username'])).json()['id'] for _ in range(3)]
        client.patch(f'/api/letters/{ids[0]}?folder=received', headers=b, json={'read': True})
        client.delete(f'/api/letters/{ids[1]}?folder=received', headers=b)
        delivered = []
        client.app.state.push.sender = lambda token, ident: delivered.append(ident) or True
        client.app.state.push.drain()
        assert delivered == [ids[2]]
        # DELETE with a JSON body uses request(), and cannot unregister another account.
        client.request('DELETE', '/api/push/devices', headers=a, json={'token': TOKEN})
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT count(*) FROM push_devices').fetchone()[0] == 1
        client.request('DELETE', '/api/push/devices', headers=b, json={'token': TOKEN})
        client.post('/api/letters', headers=a, json=letter(bob['username']))
        client.app.state.push.drain()
        assert len(delivered) == 1


def test_push_failure_retries_without_failing_mail_and_invalid_token_removed(tmp_path):
    path = tmp_path / 'push.sqlite3'
    with TestClient(create_app(path)) as client:
        a, alice = device(client, 'An')
        b, bob = device(client, 'Bình')
        client.post('/api/push/devices', headers=b, json={'token': TOKEN})
        assert client.post('/api/letters', headers=a, json=letter(bob['username'])).status_code == 200
        def fail(*args):
            raise RuntimeError('offline')
        client.app.state.push.sender = fail
        client.app.state.push.drain()
        with closing(sqlite3.connect(path)) as db, db:
            assert db.execute('SELECT attempts FROM push_outbox').fetchone()[0] == 1
            db.execute('UPDATE push_outbox SET next_try=0')
        client.app.state.push.sender = lambda *args: False
        client.app.state.push.drain()
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT count(*) FROM push_devices').fetchone()[0] == 0
            assert db.execute('SELECT count(*) FROM push_outbox').fetchone()[0] == 0
        assert len(mailbox(client, b, 'received')) == 1


def test_token_rotation_and_transfer_do_not_leak_old_queue(tmp_path):
    path = tmp_path / 'push.sqlite3'
    with TestClient(create_app(path)) as client:
        a, alice = device(client, 'An')
        b, bob = device(client, 'Bình')
        client.post('/api/push/devices', headers=b, json={'token': TOKEN})
        client.post('/api/letters', headers=a, json=letter(bob['username']))
        client.post('/api/push/devices', headers=a, json={'token': TOKEN})
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT count(*) FROM push_outbox').fetchone()[0] == 0
            assert db.execute('SELECT user_id FROM push_devices').fetchone()[0] == alice['id']
        client.post('/api/push/devices', headers=a, json={'token': TOKEN + 'new'})
        with closing(sqlite3.connect(path)) as db:
            assert db.execute('SELECT token FROM push_devices').fetchall() == [(TOKEN + 'new',)]
