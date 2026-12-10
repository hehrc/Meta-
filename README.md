# Video Downloader — Android APK version

This is the Android version of the Universal Social Video Downloader.
The desktop version uses Tkinter, which **does not work on Android**,
so this version is rebuilt with **Kivy** — same features, phone-friendly UI.

Works for: YouTube, Instagram, Facebook, TikTok, X / Twitter, Reddit,
Vimeo, Dailymotion, Twitch + 1000 more sites via yt-dlp.

## Files in this folder

- `main.py` — the Kivy Android app (URL input, quality picker, progress, log)
- `buildozer.spec` — Buildozer config that builds the APK
- `.github/workflows/build-apk.yml` — GitHub Action that builds the APK in the cloud

## Easiest way to get the APK — GitHub Actions (no Android SDK needed)

You can't build an APK on a phone, and building locally needs
~5 GB of Android SDK + Java. The cloud build does it for you:

1. Create a free GitHub account, create a new repository, upload **all files
   from this folder** (`main.py`, `buildozer.spec`, and the `.github` folder).
2. Go to the repo → **Actions** tab → run **Build APK**.
3. Wait 10-20 minutes for the first build.
4. When it finishes, download the APK from **Artifacts → videodownloader-apk**.
5. On your phone: allow “Install unknown apps” for your browser / Files,
   open the APK, tap Install.

Videos save to `Downloads / VideoDownloader` on your phone.

## Build locally on Linux / Mac (advanced)

```bash
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip install --user --upgrade buildozer Cython==0.29.33
buildozer android debug
# APK appears in: bin/videodownloader-1.0-arm64-v8a-debug.apk
```

First build downloads the Android SDK/NDK, so allow 15-30 minutes and a stable connection.

## Notes

- Only download videos you own, that are public domain / Creative Commons,
  or that you have permission to download.
- Private / login-only Instagram & Facebook videos need cookies — try a public link first.
- For MP3 extraction the APK bundles FFmpeg via yt-dlp's dependencies where available; MP4 video works without it in most cases.
