# RuMusic

My personal YouTube Music player for **Android phone, Android Auto and Windows**. It plays in the background and on the lock screen, searches all of YouTube Music, and starts by voice ("Hey Google, play Kesariya on RuMusic").

RuMusic is a rebranded build of the open-source [Metrolist](https://github.com/MetrolistGroup/Metrolist) (GPL-3.0). It is sideloaded and never published. Metrolist's original README is at [docs/METROLIST-README.md](docs/METROLIST-README.md).

**Contents:** [Phone](#1-phone-where-everything-is) · [Make RuMusic the default](#2-make-rumusic-the-default-music-app) · [Android Auto](#3-android-auto) · [Desktop](#4-desktop-windows) · [Build & install](#5-build-and-install) · [When playback breaks](#6-when-youtube-breaks-playback)

---

## 1. Phone: where everything is

The bottom bar has three tabs: **Home**, **Search** and **Library**. The mini player sits above it on every screen. Tap it to open the full player.

| Home | Search | Player |
|:---:|:---:|:---:|
| <img src="docs/rumusic/phone-home.jpg" width="240"> | <img src="docs/rumusic/phone-search.jpg" width="240"> | <img src="docs/rumusic/phone-player.jpg" width="240"> |
| Mood chips, **Speed dial** (your most-played), recommendations. 🕘 top right = history. | Type a song or artist. **🎤** in the search bar searches by voice inside the app. Recent searches are listed below. | 🎧 / ▶ at the top switch **audio ↔ video**. Cast is top right. Bottom row: **queue**, **sleep timer** (moon), **shuffle**, **lyrics**, **repeat**, **⋮ more** (add to playlist, download, and so on). |

| Library | Account menu (tap your avatar) | Settings |
|:---:|:---:|:---:|
| <img src="docs/rumusic/phone-library.jpg" width="240"> | <img src="docs/rumusic/phone-account-menu.jpg" width="240"> | <img src="docs/rumusic/phone-settings.jpg" width="240"> |
| Chips: **Playlists**, Artists, Albums, Podcasts. Liked, Downloaded, My top 100, Cached and Uploaded come first, then your YouTube Music playlists. **Pull down to re-sync** if a playlist is missing. | Shows the signed-in account (**Photo Singh**, the one that owns the playlists). ⇥ = sign out or switch account. Also Statistics, Integrations (Last.fm, Discord…) and **Settings**. | **Appearance** (theme), **Content** (language, country), **Player and audio** (audio quality, queue, skip silence…), **Lyrics**, **Privacy**, **Storage & data** (downloads, cache). |

### Background and lock screen
- Playback keeps going with the screen off. Controls show on the **lock screen**, in the **notification shade** and on **Bluetooth / headphone buttons**. Unplugging headphones pauses.
- If the phone ever stops playback in the background: **Phone Settings → Apps → RuMusic → Battery → Unrestricted**.

### Voice
- Say **"Hey Google, play *song name* on RuMusic"**. The words "on RuMusic" matter: without them Google picks its own default music service.
- To test from the PC: `adb shell am start -a android.media.action.MEDIA_PLAY_FROM_SEARCH --es query "kesariya" com.rumusic.app`

---

## 2. Make RuMusic the default music app

Android has no "default music player" setting. Whichever app **played last** owns the play button: Bluetooth, headphones, the lock screen and Android Auto. To keep RuMusic as the default:

1. **Remove YouTube Music from the phone** (done on 2026-12-14):
   **Phone Settings → Apps → YouTube Music → Uninstall → OK.**
   Over adb, `adb shell am start -a android.intent.action.DELETE -d package:com.google.android.apps.youtube.music` opens the same confirmation.
   *(Not to be confused with the **YouTube** app, which is a different app.)*
2. **Play one song in RuMusic.** From then on, Bluetooth, headphone and car play buttons resume RuMusic.
3. **Voice:** always end with **"…on RuMusic"**. Google's own *default music service* list (Google app → Settings → Google Assistant / Gemini → **Music**) shows only Google's partner services. A sideloaded app like RuMusic usually isn't listed. If it is on your phone, pick it there, and then "play X" works without "on RuMusic".
4. **Android Auto:** hide the other music apps so the car only offers RuMusic. See [step 3.4](#34-make-rumusic-the-only-music-app-in-the-car).
5. **Other players on this phone** (Samsung Music, YMusic V4) can take over the play button too. Untick them in Android Auto, or uninstall them the same way as step 1 if you no longer use them.

---

## 3. Android Auto

RuMusic is sideloaded, so Android Auto hides it until **Unknown sources** is on. This is a one-time setup, already done on this phone.

### 3.1 Turn on Android Auto developer mode
**Phone Settings → Connected devices → Android Auto.** Scroll to the very bottom and **tap "Version" about 10 times**, then confirm **OK**.

| Android Auto settings | Tap "Version" ×10 | Confirm |
|:---:|:---:|:---:|
| <img src="docs/rumusic/aa-1-settings.jpg" width="240"> | <img src="docs/rumusic/aa-2-version.jpg" width="240"> | <img src="docs/rumusic/aa-3-allow-dev.jpg" width="240"> |

### 3.2 Allow RuMusic (Unknown sources)
**⋮ (top right) → Developer settings → tick "Unknown sources".**

| ⋮ menu | Developer settings |
|:---:|:---:|
| <img src="docs/rumusic/aa-4-menu.jpg" width="240"> | <img src="docs/rumusic/aa-5-unknown-sources.jpg" width="240"> |

### 3.3 In the car
RuMusic appears in the car's app dock (♪ icon). The left card shows what's playing, with play, previous and next. Opening RuMusic shows **Home** and **🔍 search**. You can also say *"Hey Google, play … on RuMusic"* with the car's mic button.

| Now-playing card | RuMusic in the car |
|:---:|:---:|
| <img src="docs/rumusic/car-media-card.jpg" width="380"> | <img src="docs/rumusic/car-rumusic.jpg" width="380"> |

### 3.4 Make RuMusic the only music app in the car
**Android Auto settings → Customize launcher**: keep **RuMusic ✓** and untick the music apps you don't want (Samsung Music, YMusic V4, YouTube). You can drag RuMusic up to the top. Also keep **Start music automatically** on (Android Auto settings → Startup), so the car resumes RuMusic when it connects.

<img src="docs/rumusic/aa-6-customize-launcher.jpg" width="240">

### 3.5 Test without a car (Desktop Head Unit)
1. Install it once: `sdkmanager "extras;google;auto"`.
2. On the phone: Android Auto → **⋮ → Start head unit server**.
3. On the PC:
   ```
   adb forward tcp:5277 tcp:5277
   %LOCALAPPDATA%\Android\Sdk\extras\google\auto\desktop-head-unit.exe
   ```
4. Accept the "Welcome to Android Auto" screen on the phone the first time.
5. When done: Android Auto → ⋮ → **Quit developer mode** (optional).

---

## 4. Desktop (Windows)

<img src="docs/rumusic/desktop-home.jpg" width="640">

- **Left rail:** Home, Library, History, Statistics, Together (listen together). **Top:** search (**Ctrl+K**) and the account avatar.
- **Bottom bar:** seek bar, like, play/pause, previous/next, queue, lyrics, shuffle, repeat and volume.
- Keeps playing when minimised. The tray icon keeps it running. Keyboard **media keys** and the Windows media overlay work.
- App folder: `desktopApp\build\compose\binaries\main-release\app\RuMusic\RuMusic.exe`. Pin it to the taskbar or Start menu.

---

## 5. Build and install

### Prerequisites (Windows, one time)
- Android SDK: `sdkmanager "platforms;android-37.2" "ndk;30.0.16248370" "cmake;4.1.2"` (NDK and CMake are for the Opus decoder).
- `local.properties`, which is untracked: `sdk.dir=C:/Users/<you>/AppData/Local/Android/Sdk`
- Any JDK can launch Gradle. Gradle downloads Temurin 25.0.5.1 itself.
- After cloning: `git submodule update --init --recursive`

### Android APK
The foss flavor has only a release variant, so it must be signed. The personal keystore and its passwords are in `%USERPROFILE%\.rumusic\` (`rumusic.jks`, `signing.env`). **Back both up.** An APK signed with a different key can't update the installed RuMusic without an uninstall, and an uninstall wipes your library.
```bash
# Git Bash
set -a; . ~/.rumusic/signing.env; set +a
./gradlew :androidApp:assembleFossRelease
adb install -r androidApp/build/outputs/apk/foss/release/androidApp-foss-release.apk
```

### Desktop
```
gradlew :desktopApp:run                          # run from source
gradlew :desktopApp:createReleaseDistributable   # portable app folder (see section 4)
```

### What differs from upstream Metrolist
**`scripts/rumusic-rebrand.sh`** makes every code change (it's safe to run more than once):
- Android `applicationId` is `com.rumusic.app`, so it installs next to Metrolist. Kotlin packages are unchanged.
- The whole word "Metrolist" becomes "RuMusic" in all `composeResources/values*/strings.xml`. The licence line `MetrolistGroup` is kept.
- Desktop: window title, `RuMusic.exe` and the Windows packaging task names. The Linux AppImage scripts still say Metrolist.
- RuMusic builds the **foss** flavor: no Sentry crash reporting and no in-app updater (that would offer Metrolist APKs).

---

## 6. When YouTube breaks playback
YouTube changes its site every few months, and the fix lands upstream in Metrolist. Merge it in:
```bash
git fetch upstream
git merge upstream/main      # conflict in a rebranded file → git checkout --theirs <file>; in README.md → git checkout --ours README.md
bash scripts/rumusic-rebrand.sh
git commit -am "chore: merge upstream and re-apply rebrand"
```
Then rebuild and reinstall (section 5).
