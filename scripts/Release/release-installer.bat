@echo off
rem Builds the RuMusic Windows installer (Inno Setup) and uploads it to a GitHub Release.
rem Needs: JDK, dotnet SDK, Inno Setup 6 (winget install JRSoftware.InnoSetup), gh CLI logged in.
rem Run alone, it uploads to the rolling "installer" release of the public repo:
rem https://github.com/monudelhi1995/RuMusic-releases/releases/download/installer/RuMusic-Setup.exe
rem Called from release-all.bat (RELEASE_ALL set), it only builds dist\RuMusic-Setup.exe.
rem shortcut: one rolling "installer" release is overwritten each run; no per-version history.
setlocal
set "GH_REPO=monudelhi1995/RuMusic-releases"
cd /d "%~dp0..\.."

set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (echo Inno Setup 6 not found. Run: winget install JRSoftware.InnoSetup & exit /b 1)

for /f "tokens=2 delims==" %%v in ('findstr /b /c:"appVersion=" gradle.properties') do (
  if not defined version set "version=%%v"
)

rem The desktop app bundles the WebView2 login helper; build it if missing.
set "HELPER_OUT=desktopApp\src\desktopMain\resources\windows"
if not exist "%HELPER_OUT%\metro-wv2-helper.exe" (
  dotnet publish metro-wv2-helper\metro-wv2-helper.csproj --configuration Release --runtime win-x64 --self-contained true --output "%HELPER_OUT%" -p:PublishSingleFile=true -p:IncludeNativeLibrariesForSelfExtract=true -p:DebugType=None -p:DebugSymbols=false -p:PublishReadyToRun=true || exit /b 1
)

call .\gradlew.bat :desktopApp:createReleaseDistributable -Pmetrolist.debug=false || exit /b 1

set "APP_DIR=%CD%\desktopApp\build\compose\binaries\main-release\app\RuMusic"
if not exist "%APP_DIR%\RuMusic.exe" (echo Missing %APP_DIR%\RuMusic.exe & exit /b 1)

set "OUT=%CD%\dist"
if not exist "%OUT%" mkdir "%OUT%"
"%ISCC%" /Q "/DAppVersion=%version%" "/DSourceDir=%APP_DIR%" "/DOutDir=%OUT%" scripts\installer\RuMusic.iss || exit /b 1

if defined RELEASE_ALL exit /b 0

rem --latest=false keeps the versioned release as "latest" for the website download buttons.
gh release view installer >nul 2>&1 || gh release create installer --latest=false --title "RuMusic Windows installer" --notes "Rolling release: latest Windows installer." || exit /b 1
gh release upload installer "%OUT%\RuMusic-Setup.exe" --clobber || exit /b 1
gh release edit installer --notes "RuMusic %version% Windows installer." >nul
echo Uploaded: https://github.com/%GH_REPO%/releases/download/installer/RuMusic-Setup.exe
