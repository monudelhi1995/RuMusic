@echo off
rem Builds the RuMusic iPhone app (unsigned dist\RuMusic.ipa). iOS apps only build on a Mac, so this runs the
rem "Build iOS" workflow on GitHub's macOS runners (free for the public code repo) and downloads the result.
rem It builds origin/main, so push the commit you want first (release-all.bat does, via release-apk.bat).
rem Install the IPA with AltStore, SideStore or Sideloadly; they sign it with your Apple ID.
rem Needs: gh CLI logged in. Takes about 20-40 minutes.
rem Run alone, it uploads to the rolling "ios" release of the public repo:
rem https://github.com/monudelhi1995/RuMusic-releases/releases/download/ios/RuMusic.ipa
rem Called from release-all.bat (RELEASE_ALL set), it only builds dist\RuMusic.ipa.
setlocal
set "GH_REPO=monudelhi1995/RuMusic-releases"
set "CODE_REPO=monudelhi1995/RuMusic"
cd /d "%~dp0..\.."

set "runurl="
for /f "delims=" %%u in ('gh workflow run build-ios.yml -R %CODE_REPO% --ref main 2^>^&1 ^| findstr /c:"/actions/runs/"') do set "runurl=%%u"
if not defined runurl (echo Starting the iOS build failed. & exit /b 1)
rem The run id is the last part of the run URL.
for %%i in ("%runurl:/=" "%") do set "runid=%%~i"
set "runid=%runid: =%"
echo iOS build started: %runurl%

gh run watch %runid% -R %CODE_REPO% --exit-status --interval 30 >nul || (echo iOS build failed, see %runurl% & exit /b 1)

if not exist dist mkdir dist
if exist dist\ios rmdir /s /q dist\ios
gh run download %runid% -R %CODE_REPO% -n RuMusic-iOS-IPA -D dist\ios || (echo Downloading the IPA failed. & exit /b 1)
copy /y dist\ios\RuMusic.ipa dist\RuMusic.ipa >nul || exit /b 1
rmdir /s /q dist\ios
echo iOS app ready: dist\RuMusic.ipa

if defined RELEASE_ALL exit /b 0

rem --latest=false keeps the versioned release as "latest" for the website download buttons.
gh release view ios >nul 2>&1 || gh release create ios --latest=false --title "RuMusic for iPhone" --notes "Rolling release: latest iPhone app." || exit /b 1
gh release upload ios dist\RuMusic.ipa --clobber || exit /b 1
echo Uploaded: https://github.com/%GH_REPO%/releases/download/ios/RuMusic.ipa
