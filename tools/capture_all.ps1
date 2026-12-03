$ErrorActionPreference = 'Stop'
$root = 'D:\Projects\ygo-rogue-arabic'
python -c "import zipfile,shutil; from pathlib import Path; apk=Path(r'D:\Projects\ygo-rogue-arabic\releases\YGO-Rogue-Arabic.apk'); out=Path(r'D:\Projects\ygo-rogue-arabic\temp\apk-web-final'); shutil.rmtree(out,ignore_errors=True); z=zipfile.ZipFile(apk); names=[n for n in z.namelist() if n.startswith('assets/web/') and not n.endswith('/')]; z.extractall(out,names); print(len(names),'files')"
$server = Start-Process -FilePath 'python' -ArgumentList '-m','http.server','8773','--bind','127.0.0.1' -WorkingDirectory "$root\temp\apk-web-final\assets\web" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
$env:PLAYWRIGHT_MODULE = 'C:\Users\Nawassy\AppData\Local\Temp\opencode\pw\node_modules\playwright-core'
try {
  node "$root\tools\ar_shots_all.cjs" 'http://127.0.0.1:8773/' "$root\temp\ar-final"
  node "$root\tools\ar_settings.cjs" 'http://127.0.0.1:8773/' "$root\temp\ar-final"
}
finally {
  Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue
}
