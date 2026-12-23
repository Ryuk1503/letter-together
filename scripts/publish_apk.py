"""Publish an already built release APK and verify its public download checksum."""
import hashlib
import subprocess
from urllib.error import HTTPError
from urllib.request import urlopen

from alwaysdata import ROOT, load_settings
from deploy_alwaysdata import Deployment


def main():
    deployment=Deployment(load_settings(ROOT/".env.alwaysdata"))
    apk=ROOT/"dist/letter-together-0.1.10.apk"
    expected=hashlib.sha256(apk.read_bytes()).hexdigest()
    url=deployment.base+"/updates/"+apk.name
    try:
        with urlopen(url,timeout=30) as response:existing=hashlib.sha256(response.read(20*1024*1024)).hexdigest()
        if existing!=expected:raise ValueError("APK version already published; increase native version before replacing it")
        print("APK already published and verified: "+url);return
    except HTTPError as error:
        if error.code!=404:raise
    destination=deployment.home+"/letter-together-data/updates"
    deployment.ssh(f"from pathlib import Path\nPath({destination!r}).mkdir(parents=True,exist_ok=True)\n")
    subprocess.run(["scp",*deployment.options,str(apk),deployment.target+":"+destination+"/"+apk.name+".incoming"],check=True,timeout=120)
    deployment.ssh(f"import os\nfrom pathlib import Path\np=Path({destination!r})\nos.replace(p/{(apk.name+'.incoming')!r},p/{apk.name!r})\n")
    with urlopen(url,timeout=30) as response:actual=hashlib.sha256(response.read(20*1024*1024)).hexdigest()
    if actual!=expected:raise ValueError("Published APK checksum mismatch")
    print("APK download verified: "+url)


if __name__=="__main__":main()
