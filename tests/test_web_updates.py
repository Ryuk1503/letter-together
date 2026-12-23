import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import release_web
from deploy_alwaysdata import bundle


def test_signed_bundle_only_contains_public_web(monkeypatch):
    key=ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(release_web,"signing_key",lambda:key)
    data,envelope=release_web.signed_bundle(2,"https://lettertogether.alwaysdata.net")
    signed=json.loads(envelope);payload=base64.b64decode(signed["payload"])
    key.public_key().verify(base64.b64decode(signed["signature"]),payload,ec.ECDSA(hashes.SHA256()))
    info=json.loads(payload)
    assert info["size"]==len(data) and info["sha256"]==hashlib.sha256(data).hexdigest()
    assert info["version"]==2 and info["minNative"]==1
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names=archive.namelist()
        assert {"index.html","online.js","runtime-config.js"}.issubset(names)
        assert all(name in {"index.html","online.js","runtime-config.js"} or name.startswith(("fonts/","assets/")) for name in names)
        assert not any(".env" in name or ".secrets" in name or name.endswith((".pem",".jks",".py")) for name in names)
        config=archive.read("runtime-config.js").decode()
        assert '"webVersion": 2' in config and '"mode": "online"' in config
    with pytest.raises(InvalidSignature):
        key.public_key().verify(base64.b64decode(signed["signature"]),payload+b" ",ec.ECDSA(hashes.SHA256()))


def test_deploy_archive_excludes_admin_secrets(tmp_path):
    archive=tmp_path/"backend.zip"
    assert len(bundle(archive))==12
    with zipfile.ZipFile(archive) as zipped:
        assert "backend/app.py" in zipped.namelist()
        assert "prototype/index.html" in zipped.namelist()
        assert not any(".env" in name or ".secrets" in name or ".venv" in name or "preview-" in name for name in zipped.namelist())


def test_noel_update_requires_compatible_native(monkeypatch):
    key=ec.generate_private_key(ec.SECP256R1())
    monkeypatch.setattr(release_web,'signing_key',lambda:key)
    data,envelope=release_web.signed_bundle(34,'https://lettertogether.alwaysdata.net',min_native=11)
    signed=json.loads(envelope);payload=base64.b64decode(signed['payload'])
    key.public_key().verify(base64.b64decode(signed['signature']),payload,ec.ECDSA(hashes.SHA256()))
    assert json.loads(payload)['minNative']==11
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        html = archive.read('index.html').decode()
        for name in ('noel-snow.svg', 'noel-lights.svg', 'noel-pines.svg'):
            assert 'assets/' + name in html
            assert archive.read('assets/' + name).decode('utf-8-sig').startswith('<svg')
