@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "mode=%~1"
set "TRSARG="
if not defined mode set "mode=check"
title Trainz 22 DLSS ^& Frame Generation Enabler
echo Trainz 22 DLSS ^& Frame Generation Enabler  /  %mode%
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
set "TRSPY=%LOCALAPPDATA%\TRS22Combo\Python-3.14.4-x64"
set "TRSBASE=%~dp0"
if not exist "%~dp0Trainz.py" goto incomplete
if not exist "%PS%" goto fail
cd /d "%SystemRoot%\System32" || goto fail
echo [1/5] Memeriksa Python Windows x64 versi 3.10 atau lebih baru...
set "PROBE=import sys,struct,ssl,ctypes,zipfile;print('Python',sys.version.split()[0],sys.executable);sys.exit(0 if sys.version_info >= (3,10) and struct.calcsize('P')==8 else 1)"
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYLAUNCHER_ALWAYS_INSTALL="
> "%TRSBASE%stage.txt" echo 5 Mencari Python x64
if exist "%TRSPY%\python.exe" goto local
for /f "delims=" %%F in ('where.exe python.exe 2^>nul ^| findstr.exe /i /v /l /c:"\WindowsApps\"') do (
  "%%F" -I -c "%PROBE%" 2>nul
  if not errorlevel 1 (
    set "PYEXE=%%F"
    goto run
  )
)
for /f "delims=" %%F in ('where.exe py.exe 2^>nul ^| findstr.exe /i /v /l /c:"\WindowsApps\"') do (
  "%%F" -3 -I -c "%PROBE%" 2>nul
  if not errorlevel 1 (
    set "PYEXE=%%F"
    set "TRSARG=-3"
    goto run
  )
)
for /d %%D in ("%LocalAppData%\Programs\Python\Python3*" "%ProgramFiles%\Python3*") do if exist "%%~fD\python.exe" (
  "%%~fD\python.exe" -I -c "%PROBE%" 2>nul
  if not errorlevel 1 (
    set "PYEXE=%%~fD\python.exe"
    goto run
  )
)
:download
> "%TRSBASE%stage.txt" echo 10 Mengunduh Python privat dari python.org
echo       Menyiapkan runtime privat...
echo       Sumber https://www.python.org/ftp/python/3.14.4/python-3.14.4-embed-amd64.zip
echo       Tujuan "%TRSPY%"
"%PS%" -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $target=$env:TRSPY; $base=Split-Path -Parent $target; [void][IO.Directory]::CreateDirectory($base); if(Test-Path -LiteralPath $target){throw 'Folder Python privat tidak lengkap. Periksa folder tersebut.'}; $tmp=Join-Path $base ([guid]::NewGuid().ToString()); [void][IO.Directory]::CreateDirectory($tmp); try { $name='python-3.14.4-embed-amd64.zip'; $file=Join-Path $tmp $name; $offline=Join-Path $env:TRSBASE $name; if(Test-Path -LiteralPath $offline -PathType Leaf){Copy-Item -LiteralPath $offline -Destination $file}else{Write-Host '      Mengunduh Python dari python.org (sekitar 12 MB)...'; [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -UseBasicParsing -Uri ('https://www.python.org/ftp/python/3.14.4/'+$name) -OutFile $file -TimeoutSec 120}; Write-Host '      Memverifikasi SHA-256 Python...'; if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne 'cda80a9b1e75c0f1b4f9872ca1b417f0d19bce32facc811aea9180e70fad5fb9'){throw 'SHA-256 Python berbeda. Dibatalkan.'}; Write-Host '      Memasang Python lokal...'; Add-Type -AssemblyName System.IO.Compression.FileSystem; $stage=Join-Path $tmp 'runtime'; [IO.Compression.ZipFile]::ExtractToDirectory($file,$stage); [IO.Directory]::Move($stage,$target) } finally {Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue}"
if errorlevel 1 goto fail
:local
> "%TRSBASE%stage.txt" echo 19 Memeriksa runtime privat
set "PYEXE=%TRSPY%\python.exe"
"%PS%" -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; if((Get-FileHash -LiteralPath $env:PYEXE -Algorithm SHA256).Hash -ne '7ca24f26d6e3f463419ee4f537ddd3acd312c38fe45e678cce08572f26a8bd1a'){throw 'Python privat berubah. Dibatalkan.'}"
if errorlevel 1 goto fail
"%PYEXE%" -I -c "%PROBE%"
if errorlevel 1 goto fail
:run
"%PYEXE%" %TRSARG% -I -u "%~dp0Trainz.py" "%mode%"
if errorlevel 1 goto fail
echo.
echo Selesai.
> "%TRSBASE%success" echo OK
> "%TRSBASE%done" echo DONE
exit /b 0
:incomplete
echo Paket tidak lengkap.
:fail
> "%TRSBASE%failure" echo STOP
echo STOP. Periksa pesan di atas. Jangan timpa file yang tidak dikenal.
pause
> "%TRSBASE%done" echo DONE
exit /b 1
