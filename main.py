"""
Universal Social Video Downloader - Android / Kivy version
============================================================
Same downloader as the desktop version, rebuilt for Android.
Tkinter does NOT work on Android, so this version uses Kivy.

Platforms: YouTube, Instagram, Facebook, TikTok, X/Twitter,
Reddit, Vimeo, Dailymotion, Twitch + 1000 more via yt-dlp.

Build to APK with Buildozer (see buildozer.spec and README):
    buildozer android debug
Or push to GitHub - the included Action builds the APK for you.
"""

import os
import re
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.utils import platform

try:
    import yt_dlp
    HAS_YTDLP = True
except ImportError:
    HAS_YTDLP = False


PLATFORMS = [
    ("YouTube", r"(youtube\.com|youtu\.be)"),
    ("Instagram", r"instagram\.com"),
    ("Facebook", r"(facebook\.com|fb\.watch)"),
    ("TikTok", r"tiktok\.com"),
    ("X / Twitter", r"(twitter\.com|x\.com)"),
    ("Reddit", r"reddit\.com"),
    ("Vimeo", r"vimeo\.com"),
    ("Dailymotion", r"dailymotion\.com"),
    ("Twitch", r"twitch\.tv"),
]

def detect_platform(url: str) -> str:
    u = url.lower()
    for name, pat in PLATFORMS:
        if re.search(pat, u):
            return name
    return "Other site (yt-dlp supported)" if u.startswith("http") else "Paste a video link"

def get_download_folder():
    if platform == "android":
        # Public Downloads folder on Android
        for p in [
            "/storage/emulated/0/Download/VideoDownloader",
            "/sdcard/Download/VideoDownloader",
        ]:
            try:
                os.makedirs(p, exist_ok=True)
                return p
            except Exception:
                continue
        from kivy.app import App as _App
        return _App.get_running_app().user_data_dir
    return os.path.join(os.path.expanduser("~"), "Downloads", "VideoDownloader")


class DownloaderLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=10, **kwargs)
        self.is_downloading = False
        self.download_folder = get_download_folder()

        self.add_widget(Label(text="⬇ Universal Video Downloader",
                              font_size="22sp", bold=True, size_hint_y=None, height=36,
                              halign="left", valign="middle"))
        self.add_widget(Label(text="YouTube • Instagram • Facebook • TikTok • X • Reddit • Vimeo",
                              font_size="13sp", color=(0.6, 0.65, 0.75, 1),
                              size_hint_y=None, height=20))

        self.add_widget(Label(text="Video URL", size_hint_y=None, height=22, halign="left"))
        self.url_input = TextInput(hint_text="Paste video link here…", multiline=False,
                                   size_hint_y=None, height=48, font_size="15sp")
        self.url_input.bind(text=self.on_url_change)
        self.add_widget(self.url_input)

        self.platform_label = Label(text="Paste a video link to detect the platform",
                                    font_size="13sp", color=(0.6, 0.65, 0.75, 1),
                                    size_hint_y=None, height=20, halign="left")
        self.add_widget(self.platform_label)

        paste_btn = Button(text="📋  Paste from Clipboard", size_hint_y=None, height=44)
        paste_btn.bind(on_press=self.paste_url)
        self.add_widget(paste_btn)

        self.add_widget(Label(text="Quality / Format", size_hint_y=None, height=22, halign="left"))
        self.quality = Spinner(
            text="Best quality (MP4)",
            values=["Best quality (MP4)", "1080p (MP4)", "720p (MP4)", "480p (MP4)", "Best audio only (MP3)"],
            size_hint_y=None, height=48, font_size="15sp")
        self.add_widget(self.quality)

        self.download_btn = Button(text="⬇  DOWNLOAD VIDEO", size_hint_y=None, height=54,
                                   background_color=(0.08, 0.64, 0.29, 1), bold=True, font_size="16sp")
        self.download_btn.bind(on_press=self.start_download)
        self.add_widget(self.download_btn)

        self.status_label = Label(text="Ready", size_hint_y=None, height=22,
                                  font_size="13sp", color=(0.6, 0.65, 0.75, 1))
        self.add_widget(self.status_label)

        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=12)
        self.add_widget(self.progress)

        self.add_widget(Label(text=f"Save to: {self.download_folder}",
                              font_size="12sp", color=(0.6, 0.65, 0.75, 1),
                              size_hint_y=None, height=18))

        # Log
        self.log_label = Label(text="Ready. Paste a link and tap Download.",
                               size_hint_y=None, halign="left", valign="top",
                               font_size="13sp", markup=True)
        self.log_label.bind(texture_size=self.log_label.setter("size"))
        scroll = ScrollView(size_hint=(1, 1))
        scroll.add_widget(self.log_label)
        self.add_widget(scroll)

    def log(self, msg):
        def _update(dt):
            cur = self.log_label.text
            if cur.startswith("Ready."):
                cur = ""
            self.log_label.text = (cur + "\n" + msg).strip()[-3000:]
        Clock.schedule_once(_update)

    def set_status(self, msg):
        Clock.schedule_once(lambda dt: setattr(self.status_label, "text", msg))

    def set_progress(self, val):
        Clock.schedule_once(lambda dt: setattr(self.progress, "value", val))

    def on_url_change(self, instance, value):
        if value.strip():
            self.platform_label.text = f"Detected: {detect_platform(value.strip())}"
        else:
            self.platform_label.text = "Paste a video link to detect the platform"

    def paste_url(self, *args):
        try:
            from kivy.core.clipboard import Clipboard
            text = Clipboard.paste() or ""
            if text.strip():
                self.url_input.text = text.strip()
        except Exception as e:
            self.log(f"Paste failed: {e}")

    def format_selector(self):
        q = self.quality.text
        if "audio only" in q.lower():
            return "bestaudio/best"
        if "1080p" in q:
            return "bestvideo[height<=1080]+bestaudio/best[height<=1080]"
        if "720p" in q:
            return "bestvideo[height<=720]+bestaudio/best[height<=720]"
        if "480p" in q:
            return "bestvideo[height<=480]+bestaudio/best[height<=480]"
        return "bestvideo+bestaudio/best"

    def progress_hook(self, d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if total:
                pct = downloaded / total * 100
                self.set_progress(pct)
                self.set_status(f"Downloading… {pct:.1f}%")
        elif d.get("status") == "finished":
            self.log(f"Finished, merging: {d.get('filename','')}")
            self.set_status("Merging / converting…")

    def start_download(self, *args):
        url = self.url_input.text.strip()
        if not url.startswith("http"):
            self.set_status("Please paste a valid video URL first.")
            self.log("⚠ No valid URL")
            return
        if self.is_downloading:
            return
        if not HAS_YTDLP:
            self.set_status("yt-dlp is missing in this build.")
            return

        # Android storage permission
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                request_permissions([Permission.INTERNET,
                                     Permission.READ_EXTERNAL_STORAGE,
                                     Permission.WRITE_EXTERNAL_STORAGE])
            except Exception:
                pass

        self.is_downloading = True
        self.download_btn.disabled = True
        self.download_btn.text = "Downloading…"
        self.set_progress(0)
        threading.Thread(target=self.download_worker, args=(url,), daemon=True).start()

    def download_worker(self, url):
        os.makedirs(self.download_folder, exist_ok=True)
        audio_only = "audio only" in self.quality.text.lower()

        ydl_opts = {
            "format": self.format_selector(),
            "outtmpl": os.path.join(self.download_folder, "%(title)s.%(ext)s"),
            "progress_hooks": [self.progress_hook],
            "noplaylist": True,
            "merge_output_format": "mp4",
            "quiet": True,
            "no_warnings": True,
        }
        if audio_only:
            ydl_opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]

        try:
            self.log(f"Starting: {url} ({detect_platform(url)})")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "video") if isinstance(info, dict) else "video"
            self.log(f"✓ Done: {title}")
            self.log(f"Saved to: {self.download_folder}")
            self.set_status(f"✓ Done: {title}")
            self.set_progress(100)
        except Exception as e:
            self.log(f"✗ Error: {e}")
            self.set_status(f"Error: {e}")
        finally:
            self.is_downloading = False
            Clock.schedule_once(lambda dt: self._reset_button())

    def _reset_button(self):
        self.download_btn.disabled = False
        self.download_btn.text = "⬇  DOWNLOAD VIDEO"


class VideoDownloaderApp(App):
    def build(self):
        self.title = "Video Downloader"
        return DownloaderLayout()


if __name__ == "__main__":
    VideoDownloaderApp().run()
