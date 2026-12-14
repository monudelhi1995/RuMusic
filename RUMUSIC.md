# RuMusic

A personal, rebranded build of [Metrolist](https://github.com/MetrolistGroup/Metrolist) (GPL-3.0). Everything else in this repo is upstream code. Upstream docs are in `README.md` and `docs/`.

## What changed from upstream
Every change except these docs and the keystore is made by **`scripts/rumusic-rebrand.sh`** (idempotent):
- Android `applicationId` is `com.rumusic.app`, so it installs next to Metrolist. Kotlin packages are unchanged.
- The whole word "Metrolist" becomes "RuMusic" in every `composeResources/values*/strings.xml` (app name, onboarding, settings text). `MetrolistGroup` in the licence line is kept.
- Desktop: the window title, `packageName = "RuMusic"` (`RuMusic.exe`) and the Windows zip/launcher names (`desktopApp/build.gradle.kts`, `packaging-launchers.gradle.kts`, `packaging-integrity.gradle.kts`). The Linux AppImage launcher scripts still expect `Metrolist`.
- We build the **foss** flavor: no Sentry, no in-app updater (the updater would offer Metrolist APKs).

## Prerequisites (Windows)
- Android SDK: `sdkmanager "platforms;android-37.2" "ndk;30.0.16248370" "cmake;4.1.2"`. The NDK and CMake are for the Opus decoder.
- `local.properties` containing `sdk.dir=C:/Users/<you>/AppData/Local/Android/Sdk` (untracked).
- JDK: any JDK can launch Gradle. Gradle downloads Temurin 25.0.5.1 itself (`gradle/gradle-daemon-jvm.properties`).
- `git submodule update --init --recursive` once after cloning.

## Android
The foss flavor has only a release variant, so it must be signed. The personal keystore and its passwords are in `%USERPROFILE%\.rumusic\` (`rumusic.jks`, `signing.env`). **Back up both.** A different key can't update an installed RuMusic without uninstalling it, which loses your library.
```
# Git Bash
set -a; . ~/.rumusic/signing.env; set +a
./gradlew :androidApp:assembleFossRelease
adb install -r androidApp/build/outputs/apk/foss/release/androidApp-foss-release.apk
```

- **Background / lock screen:** Media3 `MusicService` provides the notification, lock-screen and Bluetooth controls. If your phone kills it, set RuMusic to *Battery → Unrestricted*.
- **Voice:** say "Hey Google, play Kesariya on RuMusic". To test without speaking:
  `adb shell am start -a android.media.action.MEDIA_PLAY_FROM_SEARCH --es query "kesariya" com.rumusic.app`
- **Android Auto (sideloaded apps):** in the Android Auto app, tap *Version* about 10 times to unlock developer settings. Then in the ⋮ menu → *Developer settings*, enable *Unknown sources*. To test on a PC, use the Desktop Head Unit from SDK Manager → SDK Tools.

## Desktop (Windows)
```
gradlew :desktopApp:run                          # run from source
gradlew :desktopApp:createReleaseDistributable   # portable app in desktopApp\build\compose\binaries\main-release\app\RuMusic
```
Media keys and the Windows media overlay work through `SystemMediaManager`. The tray icon keeps it running in the background.

## When YouTube breaks playback
Merge upstream (YouTube changes are fixed there):
```
git fetch upstream
git merge upstream/main      # on a conflict in a rebranded file: git checkout --theirs <file>
bash scripts/rumusic-rebrand.sh
git commit -am "chore: merge upstream and re-apply rebrand"
```
Then rebuild.
