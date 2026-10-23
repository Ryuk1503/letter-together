"""Build the public web payload. Explicit allowlist excludes credentials and backend code."""
import base64
import json
from pathlib import Path
import sys

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec

ROOT = Path(__file__).resolve().parents[1]


def signing_key():
    path = ROOT / ".secrets" / "update-signing.pem"
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        key = ec.generate_private_key(ec.SECP256R1())
        with path.open("xb") as stream:
            stream.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption()))
    key = serialization.load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, ec.EllipticCurvePrivateKey) or not isinstance(key.curve, ec.SECP256R1):
        raise ValueError("Expected the original P-256 update signing key")
    return key


def files(version, base="https://lettertogether.alwaysdata.net"):
    if version < 1:
        raise ValueError("Web version must be positive")
    values = {}
    for name in ("index.html", "online.js"):
        values[name] = (ROOT / "prototype" / name).read_bytes()
    for directory in ("fonts", "assets"):
        for path in (ROOT / "prototype" / directory).rglob("*"):
            if path.is_file():
                values[path.relative_to(ROOT / "prototype").as_posix()] = path.read_bytes()
    config = {"mode": "online", "apiBase": base + "/api", "appVersion": "0.1.0", "webVersion": version, "updatesUrl": base + "/updates/manifest.json"}
    values["runtime-config.js"] = ("window.LETTER_CONFIG=" + json.dumps(config, ensure_ascii=True) + ";").encode()
    return values


def prepare_android(version):
    destination = ROOT / "android/app/build/generated/letter-assets"
    # Delete only previous generated public files; never touch .secrets or app data.
    if destination.exists():
        for path in sorted(destination.rglob("*"), reverse=True):
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                path.rmdir()
    destination.mkdir(parents=True, exist_ok=True)
    for name, data in files(version).items():
        path = destination / "web" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    public = signing_key().public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    (destination / "update-public-key.txt").write_text(base64.b64encode(public).decode(), encoding="ascii")
    (destination / "web-version.json").write_text(json.dumps({"version": version}), encoding="ascii")
    return destination


if __name__ == "__main__":
    prepare_android(int(sys.argv[1]) if len(sys.argv)>1 else 1)
    print("Prepared public Android assets and update verification key.")
