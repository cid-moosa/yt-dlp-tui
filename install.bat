@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

:: ============================================================
:: ENABLE ANSI COLORS (registry + live Win32 API activation)
:: ============================================================
reg add "HKCU\Console" /v "VirtualTerminalLevel" /t REG_DWORD /d "1" /f >nul 2>&1
powershell -NoProfile -Command ^
  "& { $t = Add-Type -MemberDefinition '[DllImport(\"kernel32.dll\")]public static extern bool SetConsoleMode(IntPtr h,int m);[DllImport(\"kernel32.dll\")]public static extern IntPtr GetStdHandle(int n);' -Name K -PassThru; $t::SetConsoleMode($t::GetStdHandle(-11),7) }" ^
  >nul 2>&1

:: Build ESC character (ASCII 27) safely
for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"

:: Color variables (ASCII-safe, no Unicode)
set "CY=!ESC![96m"
set "GR=!ESC![92m"
set "YE=!ESC![93m"
set "RD=!ESC![91m"
set "MA=!ESC![95m"
set "RS=!ESC![0m"

:: ============================================================
:: ADMIN CHECK
:: ============================================================
net session >nul 2>&1
if !errorlevel! neq 0 (
    echo.
    echo !RD!  ==========================================================!RS!
    echo !RD!  [!] ADMINISTRATOR PRIVILEGES REQUIRED                     !RS!
    echo !RD!  ==========================================================!RS!
    echo !YE!  Right-click this file and select "Run as Administrator"   !RS!
    echo.
    pause
    exit /b 1
)

:: Ensure we are running from the script directory (fixes path issues as Admin)
cd /d "%~dp0"

:: ============================================================
:: FULLSCREEN + BANNER
:: ============================================================
cls
echo !YE!  [*] Initializing Smart Installer...!RS!
powershell -command "$w=New-Object -ComObject wscript.shell;$w.SendKeys('{F11}')"
ping 127.0.0.1 -n 2 >nul

<nul set /p "=!ESC![1;1H!ESC![J"
echo !MA!  ==================================================================!RS!
echo !CY!       YT-DLP NEON DASHBOARD  --  SMART INSTALLER v2.0            !RS!
echo !MA!  ==================================================================!RS!
echo.
echo !YE!  [*] Syncing package database (please wait)...!RS!
winget source update >nul 2>&1

:: ============================================================
:: ANIMATED LOADING BAR  (cursor-home keeps it in-place)
:: ============================================================
for /L %%p in (1,1,50) do (
    set /a "si=%%p %% 4"
    if !si!==0 set "sc=|"
    if !si!==1 set "sc=/"
    if !si!==2 set "sc=-"
    if !si!==3 set "sc=^\"

    set "bar="
    for /L %%b in (1,1,%%p) do set "bar=!bar!#"
    set /a "sLen=50-%%p"
    set "pad="
    if !sLen! gtr 0 for /L %%s in (1,1,!sLen!) do set "pad=!pad! "
    set /a "pct=%%p*2"

    <nul set /p "=!ESC![1;1H"
    echo !MA!  ==================================================================!RS!
    echo !CY!       YT-DLP NEON DASHBOARD  --  SMART INSTALLER v2.0            !RS!
    echo !MA!  ==================================================================!RS!
    echo.
    echo !GR!  [+] Package database synced.!RS!
    echo.
    echo !CY!  !sc! Scanning: !YE!!pct!%% !GR![!bar!!pad!]!RS!
    <nul set /p "=!ESC![J"
    for /L %%d in (1,1,800) do rem
)

echo.
echo !GR!  [+] Scan complete.!RS!
echo.

:: ============================================================
:: PHASE 1 -- SYSTEM BINARIES (winget)
:: ============================================================
<nul set /p "=!ESC![1;1H!ESC![J"
echo !MA!  ==================================================================!RS!
echo !CY!   PHASE 1 of 2  --  SYSTEM BINARIES (FFmpeg + yt-dlp)           !RS!
echo !MA!  ==================================================================!RS!
echo.

echo !YE!  [1/2] Installing FFmpeg (Video/Audio Engine)...!RS!
winget install -e --id gyan.ffmpeg --scope machine --accept-package-agreements
if !errorlevel! neq 0 echo !YE!  [~] Already installed or skipped. Continuing...!RS!
echo.

echo !YE!  [2/2] Installing yt-dlp system binary...!RS!
winget install -e --id yt-dlp.yt-dlp --scope machine --accept-package-agreements
if !errorlevel! neq 0 echo !YE!  [~] Already installed or skipped. Continuing...!RS!
echo.

echo !GR!  [+] Phase 1 complete!!RS!
echo.

:: ============================================================
:: PHASE 2 -- SMART PYTHON PACKAGE CHECK
:: ============================================================
<nul set /p "=!ESC![1;1H!ESC![J"
echo !MA!  ==================================================================!RS!
echo !CY!   PHASE 2 of 2  --  PYTHON LIBRARIES (smart dependency check)   !RS!
echo !MA!  ==================================================================!RS!
echo.

:: Verify Python
echo !CY!  [*] Checking Python...!RS!
python --version >nul 2>&1
if !errorlevel! neq 0 (
    echo !RD!  [ERROR] Python not found!!RS!
    echo !YE!  Download from https://www.python.org/downloads/!RS!
    echo !YE!  Check "Add Python to PATH" during install!!RS!
    echo.
    pause
    exit /b 1
)
for /f "tokens=*" %%v in ('python --version 2^>^&1') do echo !GR!  [+] Found: %%v!RS!
echo.

:: Verify pip
python -m pip --version >nul 2>&1
if !errorlevel! neq 0 (
    echo !RD!  [ERROR] pip not found. Reinstall Python with pip included.!RS!
    pause
    exit /b 1
)

:: Smart spinner scan
echo !CY!  [*] Scanning packages...!RS!
echo.
set "MISSING="
set "si=0"

if exist "requirements.txt" (
    for /f "usebackq tokens=* eol=#" %%p in ("requirements.txt") do (
        if not "%%p"=="" (
            set /a "si=(si+1) %% 4"
            if !si!==0 set "sc=|"
            if !si!==1 set "sc=/"
            if !si!==2 set "sc=-"
            if !si!==3 set "sc=^\"
            <nul set /p "=  !CY!!sc!!RS! Checking %%p ...                    !ESC![1G"
            python -m pip show %%p >nul 2>&1
            if !errorlevel! neq 0 (
                echo !YE!  [?] MISSING  : %%p!RS!
                set "MISSING=!MISSING! %%p"
            ) else (
                echo !GR!  [+] FOUND    : %%p!RS!
            )
        )
    )
) else (
    for %%p in (textual yt-dlp rich) do (
        set /a "si=(si+1) %% 4"
        if !si!==0 set "sc=|"
        if !si!==1 set "sc=/"
        if !si!==2 set "sc=-"
        if !si!==3 set "sc=^\"
        <nul set /p "=  !CY!!sc!!RS! Checking %%p ...                    !ESC![1G"
        python -m pip show %%p >nul 2>&1
        if !errorlevel! neq 0 (
            echo !YE!  [?] MISSING  : %%p!RS!
            set "MISSING=!MISSING! %%p"
        ) else (
            echo !GR!  [+] FOUND    : %%p!RS!
        )
    )
)
echo.

if "!MISSING!"=="" (
    echo !GR!  [+] All packages already installed -- skipping download!!RS!
    echo.
    goto :self_destruct
)

:: Install only missing packages
echo !YE!  [*] Installing:!MISSING!!RS!
echo.
python -m pip install --upgrade !MISSING!
if !errorlevel! neq 0 (
    echo.
    echo !RD!  [ERROR] pip install failed!!RS!
    echo !YE!  Check internet connection and re-run as Administrator.!RS!
    pause
    exit /b 1
)
echo.
echo !GR!  [+] Phase 2 complete!!RS!
echo.

:: Success banner (ASCII art, no Unicode)
echo !GR!   _____ _    _  _____ _____ ______  _____ _____  !RS!
echo !GR!  / ____^| ^|  ^| ^|/ ____/ ____^|  ____^|/ ____/ ____^| !RS!
echo !GR! ^| (___ ^| ^|  ^| ^| ^|   ^| ^|    ^| ^|__  ^| (___(___   !RS!
echo !GR!  \___ \^| ^|  ^| ^| ^|   ^| ^|    ^|  ^|__  \___ \\___ \  !RS!
echo !GR!  ____) ^| ^|__^| ^| ^|___^| ^|____^| ^|____ ____) ^|___) ^| !RS!
echo !GR! ^|_____/ \____/ \_____\_____ ^|______^|_____/_____/  !RS!
echo.
echo !MA!  ==================================================================!RS!
echo !CY!  Setup 100%% Complete!  Run tui.bat to launch the dashboard.      !RS!
echo !MA!  ==================================================================!RS!
echo.

:: ============================================================
:: SELF-DESTRUCT PROMPT
:: ============================================================
:self_destruct
powershell -command "$w=New-Object -ComObject wscript.shell;$w.SendKeys('{F11}')"
echo.
echo !MA!  ------------------------------------------------------------------!RS!
set /p "CHOICE=  Do you want to remove the installation files? [Y/n]: "
if "!CHOICE!"=="" set "CHOICE=y"
echo.

if /i "!CHOICE!"=="y" (
    echo !GR!  [+] Removing installation files and README...!RS!
    if exist "install.sh" del /f /q "install.sh"
    if exist "tui.sh" del /f /q "tui.sh"
    if exist "requirements.txt" del /f /q "requirements.txt"
    if exist "README.md" del /f /q "README.md"
    echo !GR!  [+] Done. Goodbye!!RS!
    (goto) 2>nul & del "%~f0"
) else (
    echo !CY!  [*] Files kept. Goodbye!!RS!
    exit /b 0
)
