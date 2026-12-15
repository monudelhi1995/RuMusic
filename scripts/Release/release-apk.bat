@echo off
rem Builds the signed RuMusic APK (foss release) and pushes it to apk/RuMusic.apk on origin/main (the code repo).
rem Public download: release-all.bat uploads it to https://github.com/monudelhi1995/RuMusic-releases/releases
rem Run: scripts\Release\release-apk.bat
rem shortcut: every build adds ~14 MB to git history; move to GitHub Releases if the repo gets heavy.
setlocal
cd /d "%~dp0..\.."

rem Load KEY=VALUE lines from signing.env (values with % or ^ are not supported).
for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%USERPROFILE%\.rumusic\signing.env") do set "%%a=%%b"

call .\gradlew.bat :androidApp:assembleFossRelease || exit /b 1

if not exist apk mkdir apk
copy /y androidApp\build\outputs\apk\foss\release\androidApp-foss-release.apk apk\RuMusic.apk >nul || exit /b 1

for /f "tokens=2 delims==" %%v in ('findstr /b /c:"appVersion=" gradle.properties') do (
  if not defined version set "version=%%v"
)
for /f %%h in ('git rev-parse --short HEAD') do set "sha=%%h"

git add -f apk/RuMusic.apk || exit /b 1
git diff --cached --quiet -- apk/RuMusic.apk
if not errorlevel 1 (
  echo APK unchanged, nothing to push.
  exit /b 0
)
git commit -m "chore(apk): RuMusic %version% (%sha%)" -- apk/RuMusic.apk || exit /b 1
git push origin HEAD:main || exit /b 1
echo Pushed apk/RuMusic.apk to the code repo.
