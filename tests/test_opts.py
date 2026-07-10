# -*- coding: utf-8 -*-
from cfg import Cfg
from utils.yt_dlp_wrapper import build_opts

def test_build_opts_audio_only():
    cfg = Cfg(audio_only=True, audio_kbps="320")
    opts = build_opts(cfg, lambda d: None, None)
    assert opts["format"] == "bestaudio/best"
    assert any(pp["key"] == "FFmpegExtractAudio" and pp["preferredquality"] == "320" for pp in opts.get("postprocessors", []))

def test_build_opts_video_quality():
    cfg = Cfg(audio_only=False, quality="1080", codec="h264")
    opts = build_opts(cfg, lambda d: None, None)
    assert "bestvideo[height<=1080][vcodec^=avc1]" in opts["format"]
    assert opts["merge_output_format"] == "mp4"

def test_build_opts_playlist():
    cfg = Cfg(yes_playlist=True, pl_items="1-5")
    opts = build_opts(cfg, lambda d: None, None)
    assert opts.get("yes_playlist") is True
    assert opts.get("playlist_items") == "1-5"

def test_build_opts_no_playlist():
    cfg = Cfg(yes_playlist=False)
    opts = build_opts(cfg, lambda d: None, None)
    assert opts.get("no_playlist") is True

def test_build_opts_sponsorblock():
    cfg = Cfg(sponsorblock=True)
    opts = build_opts(cfg, lambda d: None, None)
    assert opts.get("sponsorblock_remove") == ["sponsor", "intro", "outro"]
