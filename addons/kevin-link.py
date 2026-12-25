from pathlib import Path
import ctypes as c, ctypes.wintypes as w, os,sys,time,subprocess,math
root=Path(__file__).resolve().parent
os.chdir(root)
u=c.windll.user32
k=c.WinDLL('kernel32',use_last_error=True)
k.OpenProcess.restype=k.CreateMutexW.restype=w.HANDLE
k.CloseHandle.argtypes=[w.HANDLE]
k.QueryFullProcessImageNameW.argtypes=[w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]
u.SetProcessDpiAwarenessContext(c.c_void_p(-4))
callback=c.WINFUNCTYPE(w.BOOL,w.HWND,w.LPARAM)
def path(pid):
    h=k.OpenProcess(4096,False,pid)
    if not h:return ''
    try:
        b=c.create_unicode_buffer(2048); n=w.DWORD(2048)
        return b.value.lower() if k.QueryFullProcessImageNameW(h,0,b,c.byref(n)) else ''
    finally:k.CloseHandle(h)
exe=root/'KevinGptPet.exe'
def windows():
    app=[];pets=[]
    @callback
    def visit(h,_):
        b=c.create_unicode_buffer(160)
        u.GetClassNameW(h,b,160)
        chrome=b.value.startswith('Chrome_WidgetWin')
        if not chrome and not b.value.startswith('WindowsForms10.Window.8.'):return True
        pid=w.DWORD();u.GetWindowThreadProcessId(h,c.byref(pid))
        name=path(pid.value)
        r=w.RECT();u.GetWindowRect(h,c.byref(r))
        width=r.right-r.left;height=r.bottom-r.top
        if name==str(exe).lower() and width>90 and height>90 and 0.88<width/height<1.20:
            pets.append((h,pid.value,b.value,width,height))
        if chrome and name.endswith(('\\chatgpt.exe','\\codex.exe')) and u.IsWindowVisible(h) and not u.GetWindowLongW(h,-20)&128 and (u.IsIconic(h) or (width>=350 and height>=270)):
            app.append((h,pid.value,b.value,width,height))
        return True
    u.EnumWindows(visit,0)
    return app,pets
def gaze(h):
    r=w.RECT();p=w.POINT()
    if not u.IsWindowVisible(h) or not u.GetWindowRect(h,c.byref(r)) or not u.GetCursorPos(c.byref(p)):return
    scale=(r.right-r.left)/380
    if scale<=0:return
    dx=(p.x-r.left)/scale-193; dy=(p.y-r.top)/scale-177
    dist=math.hypot(dx,dy)
    return (round(12*dx/max(dist,82)),round(12*dy/max(dist,82)),int(dist<65))
def watch():
    lock=k.CreateMutexW(None,False,'Local\\KevinWindowLinkShareV1')
    if not lock or c.get_last_error()==183:return
    child=None;opened=False;missing=0;last=None;pet=None;nextcheck=0
    while True:
        try:
            if time.monotonic()>=nextcheck:
                app,pets=windows();nextcheck=time.monotonic()+1
                pet=pets[0][0] if pets else None
                if app:
                    missing=0
                    if not opened and not pets:
                        child=subprocess.Popen([str(exe)],cwd=root)
                    if not opened and (root/'data/gpt.json').exists():
                        subprocess.Popen([sys.executable,'-I',str(root/'kevin-stats.py')],cwd=root)
                    opened=True
                else:
                    missing+=1
                    if opened and missing>=3:
                        for h,pid,*_ in pets:
                            if path(pid)==str(exe).lower():u.PostMessageW(h,16,0,0)
                        if child and child.poll() is None:
                            try:child.wait(timeout=2)
                            except subprocess.TimeoutExpired:child.terminate()
                        child=None
                        opened=False
            direction=gaze(pet) if pet else None
            if direction and direction!=last:
                tmp=Path('web/kevin-look.tmp')
                tmp.write_text('window.kevinLook='+str(list(direction))+';',encoding='ascii')
                tmp.replace('web/kevin-look.js')
                last=direction
        except OSError:pass
        time.sleep(.065 if pet else .6)
if __name__=='__main__':
    if '--test' in sys.argv:print(windows())
    else:watch()

