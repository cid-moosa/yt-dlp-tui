# -*- coding: utf-8 -*-
from dataclasses import dataclass

@dataclass
class Cfg:
    url:          str  = ""
    audio_only:   bool = False
    quality:      str  = "1080"
    codec:        str  = "any"
    audio_kbps:   str  = "0"
    yes_playlist: bool = False
    pl_items:     str  = ""
    sponsorblock: bool = False
    embed_subs:   bool = False
    embed_meta:   bool = False
    embed_thumb:  bool = False
    rate_limit:   str  = ""

G = Cfg()
