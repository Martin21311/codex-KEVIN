param(
 [string]$Destination=(Join-Path ([Environment]::GetFolderPath('LocalApplicationData')) 'KevinPetPlus'),
 [string]$Project=(Get-Location).Path,
 [string]$Thread=$env:CODEX_THREAD_ID,
 [string]$Cache,
 [switch]$TestOnly,
 [switch]$NoStartup
)
$ErrorActionPreference='Stop'
if(![Environment]::Is64BitOperatingSystem){throw 'Requires Windows x64'}
if((Get-ItemProperty 'HKLM:/SOFTWARE/Microsoft/NET Framework Setup/NDP/v4/Full').Release -lt 528040){throw 'Install Microsoft .NET Framework 4.8 first'}
$wv=@("${env:ProgramFiles(x86)}\Microsoft\EdgeWebView\Application\*\msedgewebview2.exe","$env:ProgramFiles\Microsoft\EdgeWebView\Application\*\msedgewebview2.exe","$env:LOCALAPPDATA\Microsoft\EdgeWebView\Application\*\msedgewebview2.exe")
if(!(Get-Item -Path $wv -ErrorAction SilentlyContinue)){throw 'Install Microsoft Edge WebView2 Runtime first'}
$python=$null
foreach($cmd in 'python.exe','py.exe'){
 if(Get-Command $cmd -ErrorAction SilentlyContinue){
 $candidate=& $cmd -I -c "import sys;print(sys.executable if sys.version_info>=(3,11) else '')"
 if($candidate -and (Test-Path -LiteralPath $candidate)){$python=$candidate;break}
 }
}
if(!$python){throw 'Install Python 3.11+ for Windows with pythonw.exe first'}
$pyw=Join-Path (Split-Path $python) 'pythonw.exe'
if(!(Test-Path $pyw)){throw 'Missing pythonw.exe'}
$opts=@('-I',"$PSScriptRoot\deploy.py",'--dest',$Destination,'--project',$Project)
if($Thread){$opts+=@('--thread',$Thread)}
if($Cache){$opts+=@('--cache',$Cache)}
if(!$TestOnly -and (Get-Process KevinGptPet -ErrorAction SilentlyContinue)){throw 'Exit existing Kevin first. No files changed.'}
$ws=New-Object -ComObject WScript.Shell
$link=Join-Path ([Environment]::GetFolderPath('Startup')) 'Kevin Pet Plus.lnk'
if(!$TestOnly -and !$NoStartup -and (Test-Path $link)){throw 'Existing shortcut preserved.'}
& $python @opts
if($LASTEXITCODE -ne 0){throw 'Deployment stopped'}
$dir=(Get-ChildItem -LiteralPath $Destination -Recurse -Filter kevin-link.py | Select-Object -First 1).DirectoryName
if(!$dir){throw 'Missing helper'}
if($TestOnly){return}
$arg='-I "'+(Join-Path $dir 'kevin-link.py')+'"'
$local=Join-Path $Destination 'Start Kevin Plus.lnk'
$sc=$ws.CreateShortcut($local)
$sc.TargetPath=$pyw
$sc.Arguments=$arg
$sc.WorkingDirectory=$dir
$sc.Save()
if(!$NoStartup){Copy-Item -LiteralPath $local -Destination $link}
Start-Process -FilePath $pyw -ArgumentList $arg -WorkingDirectory $dir -WindowStyle Hidden
Start-Sleep -Seconds 4
& $python -I (Join-Path $dir 'kevin-link.py') --test

