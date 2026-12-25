"""Windows x64. Use a new folder. Never import the sender's profile."""
from pathlib import Path
import sys, os, json, uuid, hashlib, zipfile, shutil, subprocess, tempfile, argparse
src=Path(__file__).resolve().parent
name="Kevin-GPT-Pet-v1.0.0-Windows-x64.zip"
digest="123ec06c772b87b7c7eb186b666251bd66640a74e62c0a9bc5835def107b6c26"
base="https://github.com/1y149/Kevin/releases/download/kevin-gpt-pet-v1.0.0/"
def download(asset,out):
    subprocess.run(["curl.exe","-q","--proto","=https","--proto-redir","=https","-fSL","--retry","3","--connect-timeout","30","--max-time","600","-o",str(out),base+asset],check=True)
def deploy(dest,project,thread,cache):
    if dest.exists():raise SystemExit("Existing directory preserved: "+str(dest))
    sessions=Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")/"sessions"
    sid=None
    if thread:
        try:
            key=str(uuid.UUID(thread))
            if next(sessions.rglob("rollout-*-"+key+".jsonl"),None):sid=key
        except (ValueError,OSError):pass
    dest.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        tmp=Path(tmp)
        files=cache or tmp
        archive=files/name
        sums=files/'SHA256SUMS.txt'
        if not cache:
            download(sums.name,sums)
            download(name,archive)
        if not any(line.split()==[digest,name] for line in sums.read_text(encoding='utf-8-sig').splitlines()) or hashlib.file_digest(archive.open('rb'),'sha256').hexdigest()!=digest:
            raise SystemExit("Checksum mismatch. Installation cancelled.")
        with zipfile.ZipFile(archive) as z:z.extractall(tmp/'dist')
        app=next((tmp/'dist').glob('*/程序/KevinGptPet.exe')).parent
        home=app.parent
        for f in (src/'addons').iterdir():
            if f.name in ['kevin-link.py','kevin-stats.py']:shutil.copyfile(f,app/f.name)
            if f.name in ['kevin-eyes.js','kevin-meter.js']:shutil.copyfile(f,app/'web'/f.name)
        web=app/'web'
        page=web/'index.html'
        html=page.read_bytes()
        assert html.count(b'</body>')==1
        page.write_bytes(html.replace(b'</body>',b'<script src="kevin-meter.js"></script><script src="kevin-eyes.js"></script></body>'))
        (web/'kevin-look.js').write_text('window.kevinLook=[0,0,0];')
        (web/'kevin-stats.js').write_text('window.kevinStats=null;')
        if sid:
            (app/'data/gpt.json').write_text(json.dumps(dict(sessionId=sid)),encoding='utf8')
            (app/'data/project.json').write_text(json.dumps(dict(path=str(project.resolve()))),encoding='utf8')
        else:
            (web/'kevin-meter.js').write_text("document.getElementById('foot').title='Codex offline';")
        (app/'data/run.json').write_text('{"mode":"standalone"}')
        shutil.copyfile(src/'README.md',home/'Enhancements.md')
        home.rename(dest)
    print('SHA256 OK. Installed:',dest,'Bound:',bool(sid))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    for n in ('dest','project','cache'):a.add_argument('--'+n,type=Path,required=n!='cache')
    a.add_argument('--thread',default=os.environ.get('CODEX_THREAD_ID'))
    args=a.parse_args()
    deploy(args.dest.resolve(),args.project,args.thread,args.cache)
