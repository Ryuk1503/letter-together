"""Deploy reviewed backend/web files to the configured alwaysdata site; preserve data."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import zipfile

from alwaysdata import ROOT, load_settings


def bundle(destination):
    files = []
    for folder in ("backend", "prototype"):
        for path in (ROOT / folder).rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            relative = path.relative_to(ROOT)
            allowed = (folder == "backend" and (path.suffix == ".py" or path.name == "requirements.txt")) or (folder == "prototype" and (path.suffix in {".html", ".js"} or relative.parts[1] in {"fonts", "assets"}))
            if allowed:
                files.append(path)
    digest = hashlib.sha256()
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(files):
            name = path.relative_to(ROOT).as_posix()
            data = path.read_bytes()
            digest.update(name.encode() + b"\0" + data)
            archive.writestr(name, data)
    return digest.hexdigest()[:12]


class Deployment:
    def __init__(self, settings):
        self.settings = settings
        self.self_send_admin_ids = ",".join(str(uuid.UUID(value.strip())) for value in settings.get("ALWAYSDATA_SELF_SEND_ADMIN_IDS", "").split(",") if value.strip())
        account = settings.get("ALWAYSDATA_ACCOUNT", "")
        if not re.fullmatch(r"[a-z0-9_-]+", account):
            raise ValueError("Invalid account")
        self.account = account
        self.site = settings.get("ALWAYSDATA_SITE_ID", "")
        if not self.site.isdigit():
            raise ValueError("Missing site ID")
        self.base = settings.get("ALWAYSDATA_BASE_URL", "").rstrip("/")
        if not re.fullmatch(r"https://[a-z0-9_-]+\.alwaysdata\.net", self.base):
            raise ValueError("Use the verified alwaysdata HTTPS URL")
        self.user = settings.get("ALWAYSDATA_SSH_USER", "")
        if self.user != account:
            raise ValueError("Confirm SSH account before using a different user")
        self.host = settings.get("ALWAYSDATA_SSH_HOST", "")
        if self.host != f"ssh-{account}.alwaysdata.net":
            raise ValueError("Invalid SSH host")
        key = Path(settings.get("ALWAYSDATA_SSH_KEY_PATH", ""))
        known = ROOT / ".secrets" / "alwaysdata_known_hosts"
        if not key.is_file() or not known.is_file():
            raise ValueError("SSH key or pinned known_hosts missing")
        self.options = ["-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=yes", "-o", f'UserKnownHostsFile="{known.as_posix()}"', "-o", "ConnectTimeout=20", "-i", str(key)]
        self.target = self.user + "@" + self.host
        self.home = "/home/" + account
        self.root = self.home + "/apps/letter-together"

    def api(self, method, action="", body=None):
        credential = self.settings["ALWAYSDATA_API_TOKEN"] + " account=" + self.account + ":"
        request = Request("https://api.alwaysdata.com/v1/site/"+self.site+"/"+action, method=method, data=json.dumps(body).encode() if body is not None else None, headers={"Authorization": "Basic " + base64.b64encode(credential.encode()).decode(), "Content-Type": "application/json", "alwaysdata-synchronous": "yes"})
        with urlopen(request, timeout=60) as response:
            content = response.read()
        return json.loads(content) if content else None

    def ssh(self, source):
        result = subprocess.run(["ssh", *self.options, self.target, "python -"], input=source.encode("utf-8"), stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        # Remote code is fixed by us; print progress without exposing the local config.
        output = result.stdout.decode("utf-8", errors="replace")
        if result.returncode:
            raise RuntimeError("SSH command failed: " + result.stderr.decode("utf-8", errors="replace")[-1600:])
        return output

    def install(self, archive, release):
        self.ssh(f"from pathlib import Path\np=Path({self.root!r})\np.mkdir(parents=True,exist_ok=True)\n(p/'uploads').mkdir(exist_ok=True)\n")
        remote_zip = self.root + "/uploads/" + release + ".zip"
        subprocess.run(["scp", *self.options, str(archive), self.target+":"+remote_zip], check=True, timeout=120)
        # Preserve the old symlink and make a consistent SQLite backup before deployment.
        source = f'''
import json,os,sqlite3,subprocess,sys,zipfile
from pathlib import Path
root=Path({self.root!r});release=root/'releases'/{release!r};data=Path({self.home!r})/'letter-together-data'
if release.exists():raise RuntimeError('Release already exists')
data.mkdir(mode=0o700,exist_ok=True);(data/'backups').mkdir(mode=0o700,exist_ok=True)
database=data/'letters.sqlite3'
if database.exists():
 with sqlite3.connect(database) as src,sqlite3.connect(data/'backups'/({release!r}+'.sqlite3')) as dst:src.backup(dst)
release.mkdir(parents=True)
with zipfile.ZipFile({remote_zip!r}) as archive:
 for item in archive.infolist():
  if not (release/item.filename).resolve().is_relative_to(release.resolve()):raise RuntimeError('Invalid archive path')
 archive.extractall(release)
subprocess.run([sys.executable,'-m','venv',str(release/'venv')],check=True)
subprocess.run([str(release/'venv/bin/python'),'-m','pip','install','--no-user','--disable-pip-version-check','--no-cache-dir','-r',str(release/'backend/requirements.txt')],stdout=sys.stderr,check=True)
os.environ['LETTER_DB']=str(database);os.environ['LETTER_WEB']=str(release/'prototype');os.environ['LETTER_UPDATES']=str(data/'updates')
subprocess.run([str(release/'venv/bin/python'),'-c','from backend.app import app;app.state.initialize()'],cwd=release,check=True,env=os.environ)
current=root/'current';previous=str(current.resolve()) if current.is_symlink() else None
temporary=root/('link-'+{release!r});temporary.symlink_to(release,target_is_directory=True);os.replace(temporary,current)
print(json.dumps({{'previous':previous,'release':str(release)}}))
'''
        return json.loads(self.ssh(source))

    def health(self, release):
        for _ in range(20):
            try:
                with urlopen(self.base+"/api/health", timeout=10) as response:
                    result = json.load(response)
                if result.get("ok") and result.get("release") == release:
                    return
            except (URLError, TimeoutError, ValueError):
                pass
            time.sleep(2)
        raise RuntimeError("New release health check did not pass")

    def run(self):
        artifacts = ROOT / ".artifacts"
        artifacts.mkdir(exist_ok=True)
        archive = artifacts / "backend.zip"
        digest = bundle(archive)
        release = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + digest
        previous_site = self.api("GET")
        (ROOT / ".secrets" / ("site-before-"+release+".json")).write_text(json.dumps(previous_site), encoding="utf-8")
        print("Installing release " + release)
        state = self.install(archive, release)
        command = f"{self.root}/current/venv/bin/python -m uvicorn backend.app:app --host $IP --port $PORT --proxy-headers"
        payload = {"type": "user_program", "command": command, "working_directory": "apps/letter-together/current", "environment": f"LETTER_DB={self.home}/letter-together-data/letters.sqlite3 LETTER_WEB={self.root}/current/prototype LETTER_PUBLIC_URL={self.base} LETTER_RELEASE={release}", "ssl_force": True, "cache_enabled": False}
        if self.self_send_admin_ids:
            payload["environment"] += " LETTER_SELF_SEND_ADMIN_IDS=" + self.self_send_admin_ids
        try:
            self.api("PATCH", body=payload)
            self.api("POST", "restart/")
            self.health(release)
        except Exception:
            print("Health check failed; restoring previous deployment.")
            if state["previous"]:
                self.ssh(f"import os\nfrom pathlib import Path\nr=Path({self.root!r});p=r/'rollback-link';p.symlink_to({state['previous']!r},target_is_directory=True);os.replace(p,r/'current')\n")
            fields = ["type", "environment", "ssl_force", "cache_enabled"]
            fields += ["command", "working_directory"] if previous_site.get("type") == "user_program" else ["path"]
            self.api("PATCH", body={key: previous_site.get(key) for key in fields})
            self.api("POST", "restart/")
            raise
        print("DEPLOY OK: " + self.base + "/api/health")
        print("Persistent database preserved; release " + release)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deploy", action="store_true", required=True)
    parser.parse_args()
    try:
        Deployment(load_settings(ROOT / ".env.alwaysdata")).run()
    except HTTPError as error:
        print("alwaysdata API returned HTTP " + str(error.code) + "; credentials not displayed.")
        return 1
    except (ValueError, KeyError, OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(str(error))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
