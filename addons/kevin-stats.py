from pathlib import Path
import datetime as dt, json, os, time, subprocess, sys, shutil, uuid
root=Path(__file__).resolve().parent
os.chdir(root)
def run(*args):
    return subprocess.check_output(args,creationflags=subprocess.CREATE_NO_WINDOW,stderr=subprocess.DEVNULL,timeout=5)
def read(p):
    return json.loads(p.read_bytes())
def start():
    global log
    sid=str(uuid.UUID(read(Path("data/gpt.json"))["sessionId"]))
    sessions=Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")/"sessions"
    log=next(sessions.rglob("rollout-*-"+sid+".jsonl"))
start()
offset=0
stats={"comp":0,"git":None}
daily={}
limits={}
def update():
    global offset
    if log.stat().st_size<offset:
        offset=0
        daily.clear()
        stats.clear()
        stats.update(comp=0,git=None)
        limits.clear()
    with log.open("rb") as f:
        f.seek(offset)
        for line in f:
            if not line.endswith(b"\n"):break
            offset+=len(line)
            head=line[:165]
            if b'"type":"compacted"' in head[:70]:
                stats["comp"]+=1
                continue
            if b'"type":"event_msg"' not in head or b'"type":"token_count"' not in head:continue
            try:
                event=json.loads(line)
                d=event["payload"]
                if d.get("type")!="token_count":continue
                ts=dt.datetime.fromisoformat(event["timestamp"]).astimezone()
                r=d.get("rate_limits") or {}
                if r.get("limit_id") in ("codex",None):
                    for k in ("primary","secondary"):
                        x=r.get(k)
                        if x and x.get("resets_at"):
                            limits[k]=[int(x["window_minutes"]),float(x["used_percent"]),int(x["resets_at"]),int(ts.timestamp())]
                info=d.get("info") or {}
                total=info.get("total_token_usage") or {}
                if not total:continue
                n=int(total["total_tokens"])
                day=str(ts.date())
                daily[day]=daily.get(day,0)+max(0,n-stats.get("total",0))
                stats.update(total=n,inp=total.get("input_tokens"),out=total.get("output_tokens"),cached=total.get("cached_input_tokens"),ctx=(info.get("last_token_usage") or {}).get("total_tokens"),cap=info.get("model_context_window"),at=int(ts.timestamp()))
            except (ValueError,TypeError,KeyError):continue
    stats.update(today=daily.get(str(dt.date.today()),0),quota=list(limits.values()),heartbeat=int(time.time()))
    if "total" not in stats: raise ValueError("no usage")
def git():
    folder=Path(read(Path("data/project.json"))["path"])
    if not folder.is_dir():return None
    if not any((x/".git").exists() for x in [folder,*folder.parents]):return -1
    try:
        lines=run("git","--no-optional-locks","-C",str(folder),"status","--porcelain=v1","--untracked-files=normal")
        return len(lines.splitlines())
    except Exception:return None
def publish():
    p=Path("web/kevin-stats.tmp")
    p.write_text("window.kevinStats="+json.dumps(stats,allow_nan=False)+";",encoding="utf8")
    p.replace("web/kevin-stats.js")
if __name__=="__main__":
    once="--once" in sys.argv
    if not once:
        import ctypes
        kernel=ctypes.WinDLL("kernel32",use_last_error=True)
        mutex=kernel.CreateMutexW(None,False,"Local\\KevinPetStats_"+log.stem[-36:])
        if not mutex or ctypes.get_last_error()==183:sys.exit()
    for i in range(10**9):
        try:
            if i%5==0:
                if not once and i and b"kevingptpet.exe" not in run("tasklist.exe","/fi","imagename eq KevinGptPet.exe","/nh").lower():break
                stats["git"]=git()
            update()
            publish()
            if once:print(stats);break
        except Exception:
            if once:raise
        time.sleep(4)
