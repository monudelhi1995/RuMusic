@echo off
rem RuMusic for Android TV. The RuMusic APK is universal (phones, tablets and TVs; arm and x86) and shows up in the
rem TV launcher, so the TV download is the same signed APK under a TV name: dist\RuMusic-TV.apk.
rem Run alone, it builds the APK first (release-apk.bat) and uploads to the rolling "tv" release of the public repo:
rem https://github.com/monudelhi1995/RuMusic-releases/releases/download/tv/RuMusic-TV.apk
rem Called from release-all.bat (RELEASE_ALL set), it reuses the APK release-all just built.
setlocal
set "GH_REPO=monudelhi1995/RuMusic-releases"
cd /d "%~dp0..\.."

if not defined RELEASE_ALL call "%~dp0release-apk.bat" || exit /b 1
if not exist apk\RuMusic.apk (echo Missing apk\RuMusic.apk & exit /b 1)
if not exist dist mkdir dist
copy /y apk\RuMusic.apk dist\RuMusic-TV.apk >nul || exit /b 1
echo TV app ready: dist\RuMusic-TV.apk

if defined RELEASE_ALL exit /b 0

gh release view tv >nul 2>&1 || gh release create tv --latest=false --title "RuMusic for Android TV" --notes "Rolling release: latest Android TV app." || exit /b 1
gh release upload tv dist\RuMusic-TV.apk --clobber || exit /b 1
echo Uploaded: https://github.com/%GH_REPO%/releases/download/tv/RuMusic-TV.apk
