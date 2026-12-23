"""Build a signed installable APK. Signing credentials stay in .secrets, never in Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess

from web_bundle import ROOT, prepare_android


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--web-version",type=int,default=1)
    args=parser.parse_args()
    env=os.environ.copy();env.pop("DEBUG",None)
    default_java=Path("C:/Program Files/Java/jdk-17")
    java=Path(env.get("LETTER_JAVA_HOME",default_java if default_java.is_dir() else env.get("JAVA_HOME","")))
    sdk=Path(env.get("ANDROID_HOME",Path(env.get("LOCALAPPDATA",""))/"Android/Sdk"))
    if not (java/"bin/java.exe").is_file() and not (java/"bin/java").is_file():
        raise SystemExit("Set LETTER_JAVA_HOME to JDK 17+.")
    if not (sdk/"platforms/android-36").is_dir():
        raise SystemExit("Install Android SDK 36 and set ANDROID_HOME.")
    env["JAVA_HOME"]=str(java);env["ANDROID_HOME"]=str(sdk)
    (ROOT/"android/local.properties").write_text("sdk.dir="+sdk.as_posix()+"\n",encoding="utf-8")
    private=ROOT/".secrets";private.mkdir(exist_ok=True)
    credentials=private/"android-signing.json";keystore=private/"letter-together.jks"
    if not credentials.exists():
        if keystore.exists():raise SystemExit("Existing APK key has no password record; do not overwrite it.")
        password=secrets.token_urlsafe(36)
        with credentials.open("x",encoding="utf-8") as stream:json.dump({"storePassword":password,"keyPassword":password},stream)
    passwords=json.loads(credentials.read_text(encoding="utf-8"))
    env["LETTER_STORE_PASSWORD"]=passwords["storePassword"];env["LETTER_KEY_PASSWORD"]=passwords["keyPassword"];env["LETTER_KEYSTORE"]=str(keystore)
    if not keystore.exists():
        tool=java/"bin"/("keytool.exe" if os.name=="nt" else "keytool")
        subprocess.run([str(tool),"-genkeypair","-noprompt","-storetype","PKCS12","-keystore",str(keystore),"-storepass:env","LETTER_STORE_PASSWORD","-keypass:env","LETTER_KEY_PASSWORD","-alias","lettertogether","-keyalg","RSA","-keysize","3072","-validity","10000","-dname","CN=Letter Together"],check=True,env=env)
    prepare_android(args.web_version)
    command=["cmd","/c","gradlew.bat","assembleRelease","--no-daemon","--console=plain"] if os.name=="nt" else ["./gradlew","assembleRelease","--no-daemon","--console=plain"]
    subprocess.run(command,cwd=ROOT/"android",env=env,check=True)
    source=ROOT/"android/app/build/outputs/apk/release/app-release.apk"
    destination=ROOT/"dist/letter-together-0.1.10.apk";destination.parent.mkdir(exist_ok=True);shutil.copy2(source,destination)
    destination.with_suffix(".apk.sha256").write_text(hashlib.sha256(destination.read_bytes()).hexdigest()+"  "+destination.name+"\n",encoding="ascii")
    print("Signed APK ready: "+str(destination))


if __name__=="__main__":main()
