"""YouTube URL validation and preview helpers.

This module deliberately does not download or extract YouTube media. A URL can be
previewed/identified here, but clip rendering requires an authorized local media
file or an approved media-source integration.
"""
from urllib.parse import urlparse, parse_qs
import re

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def parse_youtube_url(value: str):
    value = (value or "").strip()
    if not value:
        raise ValueError("Paste a YouTube video URL first.")
    parsed = urlparse(value)
    host = (parsed.netloc or "").lower().split(":")[0]
    video_id = None
    if host in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.strip("/").split("/")[0]
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com"}:
        if parsed.path == "/watch":
            video_id = parse_qs(parsed.query).get("v", [None])[0]
        elif parsed.path.startswith(("/shorts/", "/embed/", "/live/")):
            parts = parsed.path.strip("/").split("/")
            video_id = parts[1] if len(parts) > 1 else None
    if not video_id or not VIDEO_ID_RE.match(video_id):
        raise ValueError("This does not look like a valid YouTube video URL.")
    return video_id


def youtube_embed_url(video_id: str):
    return f"https://www.youtube-nocookie.com/embed/{video_id}"
