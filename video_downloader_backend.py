import os
import re
import shutil
import tempfile
from typing import Tuple, Dict
import yt_dlp

DOWNLOAD_FOLDER = "downloads"
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def _sanitize_filename(name: str) -> str:
    name = re.sub(r"[\\/:*?\"<>|]+", "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name or "video"

def _detect_platform(url: str) -> str:
    u = url.lower()
    if "instagram.com" in u: return "Instagram"
    if "tiktok.com" in u:    return "TikTok"
    if "youtube.com" in u or "youtu.be" in u: return "YouTube"
    if "twitter.com" in u or "x.com" in u:    return "X (Twitter)"
    if "facebook.com" in u:  return "Facebook"
    if "pinterest.com" in u: return "Pinterest"
    return "Unknown"

def get_video_info(url: str) -> Dict:
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
    return {
        "title": info.get("title") or "Untitled",
        "thumbnail": info.get("thumbnail") or "",
        "duration": info.get("duration") or 0,
        "uploader": info.get("uploader") or "",
        "view_count": info.get("view_count") or 0,
        "formats": len(info.get("formats") or []),
        "platform": _detect_platform(url),
    }

def _download_with_format(url: str, fmt: str, temp_dir: str) -> Tuple[str, Dict]:
    outtmpl = os.path.join(temp_dir, "%(title)s.%(ext)s")
    ydl_opts = {
        "format": fmt,
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        temp_path = ydl.prepare_filename(info)
    return temp_path, info

def download_video(url: str) -> Tuple[str, str]:
    """
    Try highest quality (needs FFmpeg). If that fails due to merge/ffmpeg,
    fall back to single-stream 'best' so the download still succeeds.
    """
    temp_dir = tempfile.mkdtemp(prefix="ydl_")
    try:
        try:
            # Best quality (may need ffmpeg to merge)
            temp_path, info = _download_with_format(url, "bestvideo*+bestaudio/best", temp_dir)
        except Exception as e1:
            msg = str(e1).lower()
            if "ffmpeg" in msg or "merge" in msg or "postprocess" in msg:
                # Fallback to single stream
                temp_path, info = _download_with_format(url, "best", temp_dir)
            else:
                raise

        title = _sanitize_filename(info.get("title") or "video")
        ext = os.path.splitext(temp_path)[1] or ".mp4"
        final_name = f"{title}{ext}"
        final_path = os.path.join(DOWNLOAD_FOLDER, final_name)

        if os.path.exists(final_path):
            base, ext_only = os.path.splitext(final_name)
            i = 2
            while True:
                cand = os.path.join(DOWNLOAD_FOLDER, f"{base} ({i}){ext_only}")
                if not os.path.exists(cand):
                    final_path = cand
                    final_name = os.path.basename(cand)
                    break
                i += 1

        shutil.move(temp_path, final_path)
        return os.path.abspath(final_path), final_name

    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)
