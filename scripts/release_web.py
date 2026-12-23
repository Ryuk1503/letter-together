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


def zipped(values):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(values.items()):
            archive.writestr(name, content)
    return buffer.getvalue()


def release_artifacts(version, base, min_native=1, bases=None):
    values=files(version,base)
    data=zipped(values)
    artifacts={f"web-{version}.zip":data}
    info={"version":version,"minNative":min_native,"size":len(data),"sha256":hashlib.sha256(data).hexdigest(),"url":base+f"/updates/web-{version}.zip",
          "files":{name:hashlib.sha256(content).hexdigest() for name,content in sorted(values.items())}}
    deltas=[]
    for previous,archive in sorted((bases or {}).items(),reverse=True):
        if previous>=version:raise ValueError("Delta base must precede the new version")
        with zipfile.ZipFile(io.BytesIO(archive)) as old:
            old_names=set(old.namelist())
            changed={name:content for name,content in values.items() if name not in old_names or old.read(name)!=content}
        patch=zipped(changed)
        if len(patch)>=len(data):continue
        name=f"web-{version}-from-{previous}.zip";artifacts[name]=patch
        deltas.append({"from":previous,"size":len(patch),"sha256":hashlib.sha256(patch).hexdigest(),"url":base+"/updates/"+name})
    if deltas:info["deltas"]=deltas
    payload=json.dumps(info,separators=(",",":"),sort_keys=True).encode()
    signature=signing_key().sign(payload,ec.ECDSA(hashes.SHA256()))
    envelope=json.dumps({"payload":base64.b64encode(payload).decode(),"signature":base64.b64encode(signature).decode()},separators=(",",":")).encode()
    return artifacts,envelope


def signed_bundle(version, base, min_native=1):
    artifacts,envelope=release_artifacts(version,base,min_native)
    return artifacts[f"web-{version}.zip"],envelope


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, required=True)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--min-native", type=int, default=1)
    args = parser.parse_args()
    deployment = Deployment(load_settings(ROOT / ".env.alwaysdata"))
    if args.min_native < 1:raise ValueError('Minimum native version must be positive')
    directory = ROOT / ".artifacts" / "web-updates"
    directory.mkdir(parents=True, exist_ok=True)
    candidates={int(path.stem[4:]):path for path in directory.glob("web-*.zip") if path.stem[4:].isdigit() and int(path.stem[4:])<args.version}
    bases={version:candidates[version].read_bytes() for version in sorted(candidates,reverse=True)[:3]}
    artifacts,manifest=release_artifacts(args.version,deployment.base,args.min_native,bases)
    for name,data in artifacts.items():(directory/name).write_bytes(data)
    envelope=directory/"manifest.json";envelope.write_bytes(manifest)
    (directory/f"manifest-{args.version}.json").write_bytes(manifest)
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
    uploads=[(directory/name,name+".incoming") for name in artifacts]+[(envelope,"manifest.json.incoming")]
    for path, name in uploads:
        subprocess.run(["scp", *deployment.options, str(path), deployment.target + ":" + destination + "/" + name], check=True, timeout=120)
    moves="\n".join(f"os.replace(p/{(name+'.incoming')!r},p/{name!r})" for name in artifacts)
    deployment.ssh(f"import os\nfrom pathlib import Path\np=Path({destination!r})\n{moves}\nos.replace(p/'manifest.json.incoming',p/'manifest.json')\n")
    with urlopen(deployment.base+"/updates/manifest.json", timeout=15) as response:
        if response.read() != manifest:
            raise ValueError("Published manifest did not match")
    print(f"Published signed web version {args.version}; requires native versionCode >= {args.min_native}.")


if __name__ == "__main__":
    main()
