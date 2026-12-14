#!/usr/bin/env bash
# Builds the signed RuMusic APK (foss release) and pushes it to apk/RuMusic.apk on origin/main.
# Run from Git Bash: scripts/release-apk.sh
# Download link: https://github.com/monudelhi1995/RuMusic/raw/main/apk/RuMusic.apk
# shortcut: every build adds ~14 MB to git history; move to GitHub Releases if the repo gets heavy.
set -euo pipefail
cd "$(dirname "$0")/.."

set -a; . "$HOME/.rumusic/signing.env"; set +a
./gradlew :androidApp:assembleFossRelease

mkdir -p apk
cp androidApp/build/outputs/apk/foss/release/androidApp-foss-release.apk apk/RuMusic.apk

version=$(grep -m1 '^appVersion=' gradle.properties | cut -d= -f2)
git add -f apk/RuMusic.apk
if git diff --cached --quiet -- apk/RuMusic.apk; then
  echo "APK unchanged, nothing to push."; exit 0
fi
git commit -m "chore(apk): RuMusic $version ($(git rev-parse --short HEAD))" -- apk/RuMusic.apk
git push origin HEAD:main
echo "Pushed: https://github.com/monudelhi1995/RuMusic/raw/main/apk/RuMusic.apk"
