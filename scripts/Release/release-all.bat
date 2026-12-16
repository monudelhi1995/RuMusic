@echo off
rem Releases everything: builds + pushes the signed APK, builds the iPhone app (on GitHub's Macs, ~20-40 min),
rem the Android TV APK and the Windows installer, then publishes GitHub Release v<appVersion> with RuMusic.apk,
rem RuMusic-TV.apk, RuMusic.ipa, RuMusic-Setup.exe and RuMusic-source.zip in the PUBLIC repo
rem monudelhi1995/RuMusic-releases. The code repo (monudelhi1995/RuMusic) can stay private: installed apps
rem check RuMusic-releases for updates, and the website https://monudelhi1995.github.io/RuMusic-releases/
rem links to its latest release.
rem Needs: gh CLI logged in once (gh auth login). Run: scripts\Release\release-all.bat
setlocal
rem Public repo that holds the releases and the website. gh would otherwise default to the upstream remote.
set "GH_REPO=monudelhi1995/RuMusic-releases"
rem Tells release-ios/tv/installer.bat to only build; their files are uploaded below with the others.
set "RELEASE_ALL=1"
cd /d "%~dp0..\.."

rem Every release bumps the patch version (14.1.0 -> 14.1.1) so installed apps see it as newer and show the update dialog.
for /f "tokens=2 delims==" %%v in ('findstr /b /c:"appVersion=" gradle.properties') do if not defined oldversion set "oldversion=%%v"
for /f "tokens=1-3 delims=." %%a in ("%oldversion%") do set "major=%%a" & set "minor=%%b" & set /a patch=%%c+1
set "newversion=%major%.%minor%.%patch%"
powershell -NoProfile -Command "(Get-Content gradle.properties) -replace '^appVersion=.*', 'appVersion=%newversion%' | Set-Content -Encoding ascii gradle.properties" || (echo Version bump failed. & exit /b 1)
git commit -m "chore(release): RuMusic %newversion%" -- gradle.properties || (echo Committing version %newversion% failed. & exit /b 1)
echo Releasing RuMusic %newversion% (was %oldversion%)

call "%~dp0release-apk.bat" || (echo APK release failed. & exit /b 1)
rem After release-apk.bat: it pushes the version commit to main, which the iOS build compiles.
rem The iPhone build can fail on GitHub's Macs; then the release goes out without it (add it later with release-ios.bat).
set "IPA=dist\RuMusic.ipa"
call "%~dp0release-ios.bat" || (echo iOS build failed: releasing without the iPhone app. & set "IPA=")
call "%~dp0release-tv.bat" || (echo TV release failed. & exit /b 1)
call "%~dp0release-installer.bat" || (echo Installer release failed. & exit /b 1)

cd /d "%~dp0..\.."
for /f "tokens=2 delims==" %%v in ('findstr /b /c:"appVersion=" gradle.properties') do (
  if not defined version set "version=%%v"
)
set "TAG=v%version%"

rem GPL-3.0: the source code goes with every release, because the code repo may be private.
rem The apk folder only holds built APKs, so it is left out.
git archive --format=zip -o dist\RuMusic-source.zip --prefix=RuMusic-%version%/ HEAD -- . ":(exclude)apk" || (echo Making the source zip failed. & exit /b 1)

gh release view %TAG% >nul 2>&1 || gh release create %TAG% --target main --title "RuMusic %version%" --notes "RuMusic %version%: Android APK, Android TV APK, iPhone app (unsigned IPA, install with AltStore or Sideloadly), Windows installer and source code." || (echo Creating release %TAG% failed. & exit /b 1)
gh release upload %TAG% apk\RuMusic.apk dist\RuMusic-TV.apk %IPA% dist\RuMusic-Setup.exe dist\RuMusic-source.zip --clobber || (echo Uploading assets failed. & exit /b 1)
echo Released: https://github.com/%GH_REPO%/releases/tag/%TAG%
echo Website:  https://monudelhi1995.github.io/RuMusic-releases/
