"""Publish a signed web-only update to alwaysdata. Does not replace native APK code."""
import argparse
import base64
import hashlib
import io
import json
import subprocess
from urllib.error import HTTPError
from urllib.request import urlopen
import zipfile

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from alwaysdata import ROOT, load_settings
from deploy_alwaysdata import Deployment
from web_bundle import files, signing_key


def signed_bundle(version, base):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, content in sorted(files(version, base).items()):
            archive.writestr(name, content)
    data = buffer.getvalue()
    payload = json.dumps({"version": version, "minNative": 1, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "url": base+f"/updates/web-{version}.zip"}, separators=(",",":"), sort_keys=True).encode()
    signature = signing_key().sign(payload, ec.ECDSA(hashes.SHA256()))
    envelope = json.dumps({"payload": base64.b64encode(payload).decode(), "signature": base64.b64encode(signature).decode()}, separators=(",",":")).encode()
    return data, envelope


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    deployment = Deployment(load_settings(ROOT / ".env.alwaysdata"))
    data, manifest = signed_bundle(args.version, deployment.base)
    directory = ROOT / ".artifacts" / "web-updates"
    directory.mkdir(parents=True, exist_ok=True)
    archive, envelope = directory / f"web-{args.version}.zip", directory / "manifest.json"
    archive.write_bytes(data);envelope.write_bytes(manifest)
    if not args.publish:
        print("Signed web bundle prepared (not published).")
        return
    try:
        with urlopen(deployment.base + "/updates/manifest.json", timeout=15) as response:
            previous = json.load(response)
        payload = base64.b64decode(previous["payload"])
        signing_key().public_key().verify(base64.b64decode(previous["signature"]), payload, ec.ECDSA(hashes.SHA256()))
        if args.version <= json.loads(payload)["version"]:
            raise ValueError("Increase web version; never overwrite a published version")
    except HTTPError as error:
        if error.code != 404:
            raise
    destination = deployment.home + "/letter-together-data/updates"
    deployment.ssh(f"from pathlib import Path\nPath({destination!r}).mkdir(parents=True,exist_ok=True)\n")
    for path, name in ((archive, archive.name + ".incoming"), (envelope, "manifest.json.incoming")):
        subprocess.run(["scp", *deployment.options, str(path), deployment.target + ":" + destination + "/" + name], check=True, timeout=120)
    deployment.ssh(f"import os\nfrom pathlib import Path\np=Path({destination!r})\nos.replace(p/{(archive.name+'.incoming')!r},p/{archive.name!r})\nos.replace(p/'manifest.json.incoming',p/'manifest.json')\n")
    with urlopen(deployment.base+"/updates/manifest.json", timeout=15) as response:
        if response.read() != manifest:
            raise ValueError("Published manifest did not match")
    print(f"Published signed web version {args.version}; no APK reinstall required.")


if __name__ == "__main__":
    main()
