import base64
import hashlib
import io
import json
from pathlib import Path
import sys
import zipfile

import pytest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import release_web


def decode(envelope,key):
    value=json.loads(envelope);payload=base64.b64decode(value["payload"])
    key.public_key().verify(base64.b64decode(value["signature"]),payload,ec.ECDSA(hashes.SHA256()))
    return json.loads(payload)


def test_real_small_update_reuses_images_and_fonts(monkeypatch):
    key=ec.generate_private_key(ec.SECP256R1());monkeypatch.setattr(release_web,"signing_key",lambda:key)
    previous=release_web.files(30,"https://lettertogether.alwaysdata.net")
    previous["index.html"]=b"<html>Previous title layout</html>"
    old=release_web.zipped(previous)
    artifacts,envelope=release_web.release_artifacts(31,"https://lettertogether.alwaysdata.net",11,{30:old})
    manifest=decode(envelope,key);delta=manifest["deltas"][0];patch=artifacts["web-31-from-30.zip"]
    assert delta["size"]==len(patch)<manifest["size"]*.1
    assert hashlib.sha256(patch).hexdigest()==delta["sha256"]
    with zipfile.ZipFile(io.BytesIO(patch)) as zipped:
        assert "runtime-config.js" in zipped.namelist()
        assert not any(name.startswith("fonts/") or name.endswith(".png") for name in zipped.namelist())
        with zipfile.ZipFile(io.BytesIO(old)) as previous:
            merged={name:zipped.read(name) if name in zipped.namelist() else previous.read(name) for name in manifest["files"]}
    with zipfile.ZipFile(io.BytesIO(artifacts["web-31.zip"])) as full:
        assert {name:full.read(name) for name in full.namelist()}==merged
    assert all(hashlib.sha256(value).hexdigest()==manifest["files"][name] for name,value in merged.items())
    signed=json.loads(envelope);changed=json.loads(base64.b64decode(signed["payload"]));changed["files"]["index.html"]="0"*64
    with pytest.raises(InvalidSignature):
        key.public_key().verify(base64.b64decode(signed["signature"]),json.dumps(changed).encode(),ec.ECDSA(hashes.SHA256()))


def test_delta_adds_new_files_and_removes_obsolete_files(monkeypatch):
    import random
    key=ec.generate_private_key(ec.SECP256R1());monkeypatch.setattr(release_web,"signing_key",lambda:key)
    unchanged=random.Random(7).randbytes(100000)
    before={"index.html":b"old","online.js":b"js","runtime-config.js":b"old config","assets/keep.bin":unchanged,"assets/obsolete.js":b"gone"}
    after={**before,"index.html":b"new","runtime-config.js":b"new config","assets/new.js":b"added"};del after["assets/obsolete.js"]
    monkeypatch.setattr(release_web,"files",lambda *args:after)
    artifacts,envelope=release_web.release_artifacts(3,"https://lettertogether.alwaysdata.net",11,{2:release_web.zipped(before)})
    manifest=decode(envelope,key)
    with zipfile.ZipFile(io.BytesIO(artifacts["web-3-from-2.zip"])) as delta:
        assert set(delta.namelist())=={"index.html","runtime-config.js","assets/new.js"}
    assert "assets/obsolete.js" not in manifest["files"]


def test_delta_never_uses_future_or_equal_base(monkeypatch):
    monkeypatch.setattr(release_web,"signing_key",lambda:ec.generate_private_key(ec.SECP256R1()))
    with pytest.raises(ValueError,match="precede"):
        release_web.release_artifacts(3,"https://lettertogether.alwaysdata.net",11,{3:release_web.zipped({})})
