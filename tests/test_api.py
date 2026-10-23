from concurrent.futures import ThreadPoolExecutor
import secrets
from fastapi.testclient import TestClient
import pytest

from backend.app import create_app


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(tmp_path / "letters.sqlite3")) as client:
        yield client


def device(client, name):
    headers = {"X-Device-Key": secrets.token_urlsafe(32)}
    result = client.post("/api/devices", headers=headers, json={"name": name})
    assert result.status_code == 200
    return headers, result.json()


def letter(to, client_id=None):
    return {"clientId": client_id or secrets.token_hex(16), "toId": to, "subject": "Gửi bạn", "body": "Một lá thư tiếng Việt.\n\nChúc bạn một ngày thật yên.", "style": {"font": "Mali", "size": 23, "paper": "#fffcf5"}, "envelopeId": "cream", "waxColor": "#965363"}


def mailbox(client, headers, folder):
    response = client.get("/api/letters", params={"folder": folder}, headers=headers)
    assert response.status_code == 200
    return response.json()["items"]


def test_health_and_auth(client):
    assert client.get("/api/health").json()["ok"]
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"X-Device-Key": secrets.token_urlsafe(32)}).status_code == 401
    assert client.post("/api/devices", json={"name": "Bạn"}).status_code == 401


def test_registration_idempotent_and_private(client):
    headers, person = device(client, "Ngọc An")
    assert client.post("/api/devices", headers=headers, json={"name": "Khác"}).json() == person
    assert "credential_hash" not in person and "token" not in person
    assert client.get("/api/me", headers=headers).json() == person


def test_profile_and_name_search(client):
    a, person = device(client, "Ngọc An")
    b, other = device(client, "Bạn khác")
    changed = client.patch("/api/me", headers=a, json={"username": "AN.123", "name": "Ngọc Ánh"})
    assert changed.status_code == 200 and changed.json()["username"] == "an.123"
    assert client.patch("/api/me", headers=b, json={"username": "an.123"}).status_code == 409
    found = client.get("/api/users", params={"q": "ngoc anh"}, headers=b).json()
    assert [item["name"] for item in found] == ["Ngọc Ánh"]
    assert "avatar" not in found[0]
    assert client.get("/api/users", params={"q": "_"}, headers=a).json() == []
    assert client.patch("/api/me", headers=a, json={"avatar": "javascript:alert(1)"}).status_code == 422


def test_delivery_ownership_and_format(client):
    a, alice = device(client, "An")
    b, bob = device(client, "Bình")
    c, outsider = device(client, "Khác")
    payload = letter(bob["username"])
    sent = client.post("/api/letters", headers=a, json=payload)
    assert sent.status_code == 200
    identifier = sent.json()["id"]
    received = mailbox(client, b, "received")[0]
    assert received["body"] == payload["body"] and received["envelopeId"] == "cream"
    assert not received["read"] and received["fromName"] == "An"
    assert mailbox(client, a, "sent")[0]["read"]
    assert not mailbox(client, c, "received")
    assert client.patch(f"/api/letters/{identifier}?folder=received", headers=c, json={"read": True}).status_code == 404
    assert client.delete(f"/api/letters/{identifier}?folder=sent", headers=c).status_code == 404


def test_send_retry_not_duplicate_even_concurrent(client):
    headers, person = device(client, "An")
    payload = letter(person["username"])
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda _: client.post("/api/letters", headers=headers, json=payload), range(4)))
    assert all(r.status_code == 200 for r in responses)
    assert len({r.json()["id"] for r in responses}) == 1
    assert len(mailbox(client, headers, "received")) == 1
    payload["body"] += " khác"
    assert client.post("/api/letters", headers=headers, json=payload).status_code == 409


def test_self_mail_independent_and_persistent(client):
    headers, person = device(client, "Mây")
    identifier = client.post("/api/letters", headers=headers, json=letter(person["username"])).json()["id"]
    assert client.patch(f"/api/letters/{identifier}?folder=received", headers=headers, json={"favorite": True, "read": True}).status_code == 200
    assert mailbox(client, headers, "received")[0]["favorite"]
    assert not mailbox(client, headers, "sent")[0]["favorite"]
    assert client.delete(f"/api/letters/{identifier}?folder=sent", headers=headers).status_code == 200
    assert not mailbox(client, headers, "sent")
    assert mailbox(client, headers, "received")[0]["read"]
    assert client.delete(f"/api/letters/{identifier}?folder=sent", headers=headers).status_code == 200


def test_pagination_and_validation(client):
    headers, person = device(client, "An")
    for _ in range(3):
        assert client.post("/api/letters", headers=headers, json=letter(person["username"])).status_code == 200
    first = client.get("/api/letters?folder=sent&limit=2", headers=headers).json()
    second = client.get("/api/letters?folder=sent&limit=2&offset=2", headers=headers).json()
    assert first["hasMore"] and not second["hasMore"]
    assert not ({r["id"] for r in first["items"]} & {r["id"] for r in second["items"]})
    assert client.get("/api/letters?folder=received&limit=9999", headers=headers).status_code == 422
    payload = letter(person["username"])
    payload["body"] = " "
    assert client.post("/api/letters", headers=headers, json=payload).status_code == 422
    payload = letter(person["username"])
    payload["style"]["font"] = "external-url"
    assert client.post("/api/letters", headers=headers, json=payload).status_code == 422
    assert client.post("/api/letters", headers=headers, json=letter("missing-user")).status_code == 404


def test_body_limit_and_cors(client):
    assert client.post("/api/devices", content=b"x" * 350001).status_code == 413
    response = client.options("/api/me", headers={"Origin": "https://appassets.androidplatform.net", "Access-Control-Request-Method": "GET", "Access-Control-Request-Headers": "X-Device-Key"})
    assert response.headers["access-control-allow-origin"] == "https://appassets.androidplatform.net"
    assert "access-control-allow-origin" not in client.get("/api/health", headers={"Origin": "https://evil.example"}).headers


def test_state_survives_process_restart(tmp_path):
    path = tmp_path / "persistent.sqlite3"
    with TestClient(create_app(path)) as first:
        headers, person = device(first, "An")
        first.post("/api/letters", headers=headers, json=letter(person["username"]))
    with TestClient(create_app(path)) as second:
        assert second.get("/api/me", headers=headers).json()["id"] == person["id"]
        assert len(mailbox(second, headers, "received")) == 1
