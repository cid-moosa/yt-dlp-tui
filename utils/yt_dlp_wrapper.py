# -*- coding: utf-8 -*-
import os
from typing import Any, Callable, Dict
from cfg import Cfg

DOWNLOADS_DIR = os.path.expanduser("~/Downloads")

def build_opts(cfg: Cfg, hook: Callable[[Dict[str, Any]], None], logger: Any) -> Dict[str, Any]:
    """Build yt-dlp option dictionary from configuration."""
    codec_map = {
        "h264": "[vcodec^=avc1]",
        "vp9": "[vcodec^=vp9]",
        "av1":  "[vcodec^=av01]",
        "any": "",
    }
    c = codec_map.get(cfg.codec, "")

    if cfg.audio_only:
        fmt = "bestaudio/best"
    elif cfg.quality == "best":
        fmt = f"bestvideo{c}[ext=mp4]+bestaudio[ext=m4a]/bestvideo{c}+bestaudio/best"
    else:
        h = cfg.quality
        fmt = (f"bestvideo[height<={h}]{c}[ext=mp4]+bestaudio[ext=m4a]"
               f"/bestvideo[height<={h}]{c}+bestaudio/best")

    opts: Dict[str, Any] = {
        "format":         fmt,
        "outtmpl":        os.path.join(DOWNLOADS_DIR, "%(title)s.%(ext)s"),
        "progress_hooks": [hook],
        "logger":         logger,
        "quiet":          True,
        "no_warnings":    True,
    }

    if not cfg.audio_only:
        opts["merge_output_format"] = "mp4"

    # Playlist settings
    if cfg.yes_playlist:
        opts["yes_playlist"] = True
        if cfg.pl_items:
            opts["playlist_items"] = cfg.pl_items
    else:
        opts["no_playlist"] = True

    # Post-processors
    pp = []
    if cfg.audio_only:
        pp.append({
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": cfg.audio_kbps
        })
    if cfg.embed_subs:
        opts.update({"writesubtitles": True, "writeautomaticsub": True})
        pp.append({"key": "FFmpegEmbedSubtitle"})
    if cfg.embed_meta:
        pp.append({"key": "FFmpegMetadata", "add_metadata": True})
    if cfg.embed_thumb:
        opts["writethumbnail"] = True
        pp.append({"key": "EmbedThumbnail"})
    if cfg.sponsorblock:
        opts["sponsorblock_remove"] = ["sponsor", "intro", "outro"]
    if cfg.rate_limit:
        opts["ratelimit"] = cfg.rate_limit
    if pp:
        opts["postprocessors"] = pp

    return opts
