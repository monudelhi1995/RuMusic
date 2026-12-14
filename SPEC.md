# Original spec (reference only)

> **Status (2026-12-14):** RuMusic is a rebranded fork of Metrolist, not a from-scratch build. Metrolist already covers most of this spec on Android and desktop: search, background and lock-screen playback, voice play-from-search, Android Auto, downloads, local files, playlists, queue, history and the equalizer. See `RUMUSIC.md`. Treat this file as a wishlist. Only the goals below matter.

## Owner's goals
- Personal use only, sideloaded, never on the Play Store. No ads, analytics or billing.
- Search YouTube music and play it as audio.
- Background playback, and playback with the screen locked (lock-screen, notification and Bluetooth controls).
- Voice: "Hey Google, play X on RuMusic".
- Desktop (Windows) build as well.

## Wishlist from the original YMusic-style prompt (check against Metrolist before building anything)
- Android Auto: browse (Home, Playlists, Downloads, Local), search, voice, like/shuffle custom commands, offline downloads in the car.
- Offline downloads (Wi-Fi-only option, delete all), local music (MediaStore + folder picker).
- Ten-band EQ with presets, bass boost, virtualizer, loudness normalisation.
- Sleep timer (15/30/45/60/custom/end of song) with a 30 s fade-out.
- SponsorBlock (sponsor, intro, outro, selfpromo, interaction, music_offtopic), per-category auto/button/ignore, fail silently.
- Queue: add next/end, reorder, shuffle, repeat; autoplay related songs; restore the last session.
- Optional video toggle.
- Release APK under 20 MB; no crashes when switching phone ↔ car, losing network or rotating the screen.
