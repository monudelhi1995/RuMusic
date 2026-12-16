#!/usr/bin/env bash
# Re-applies the RuMusic rebrand on top of upstream Metrolist. Idempotent: run after every `git merge upstream/main`
# (on conflicts in these files, take upstream's version, then run this).
set -euo pipefail
cd "$(dirname "$0")/.."

# UI text: the whole word "Metrolist" only, so "MetrolistGroup" (licence attribution) and lowercase URLs stay intact.
for f in shared/src/commonMain/composeResources/values*/strings.xml; do
  perl -pi -e 's/\bMetrolist\b/RuMusic/g' "$f"
done

# Android: own app id so it installs beside Metrolist.
perl -pi -e 's/applicationId = "com\.metrolist\.music"/applicationId = "com.rumusic.app"/' androidApp/build.gradle.kts

# Desktop: window title, RuMusic.exe and the Windows packaging tasks that expect that name.
perl -pi -e 's/"Metrolist Debug" else "Metrolist"/"RuMusic Debug" else "RuMusic"/' desktopApp/src/jvmMain/kotlin/com/metrolist/desktop/Main.kt
perl -pi -e 's/packageName = "Metrolist"/packageName = "RuMusic"/' desktopApp/build.gradle.kts
perl -pi -e 's/"Metrolist\.cfg"/"RuMusic.cfg"/' desktopApp/packaging-integrity.gradle.kts
perl -pi -e 's/"Metrolist\.exe"/"RuMusic.exe"/g; s/app\/Metrolist"\)\n/app\/RuMusic")\n/ if /appDirectory/; s/Metrolist-Desktop-Windows/RuMusic-Desktop-Windows/g' desktopApp/packaging-launchers.gradle.kts

# iOS: same app id as Android, RuMusic on the home screen and in prompts, RuMusic.ipa. The Xcode target and Swift module
# stay "Metrolist" (users never see them; renaming them would rename the module).
perl -pi -e 's/com\.metrolist\.MetrolistApp/com.rumusic.app/g' iosApp/Configuration/Config.xcconfig iosApp/MetrolistWidget/MetrolistWidget.xcconfig scripts/build_ios.sh scripts/test_build_ios.py
perl -pi -e 's#<string>Metrolist</string>#<string>RuMusic</string>#; s#<string>\$\(PRODUCT_NAME\)</string>#<string>RuMusic</string>#; s#<string>Metrolist uses#<string>RuMusic uses#' iosApp/Configuration/Info.plist iosApp/MetrolistWidget/Info.plist
perl -pi -e 's#dist/Metrolist\.ipa#dist/RuMusic.ipa#g' scripts/build_ios.sh scripts/test_build_ios.py .github/workflows/reusable-ios-build.yml
perl -pi -e 's#"\$dist_dir/Metrolist\.ipa"#"\$dist_dir/RuMusic.ipa"#g' scripts/build_ios.sh

echo "RuMusic rebrand applied."
