# 🎬 YT-DLP Neon Dashboard (TUI)

A highly optimized, professional **Textual User Interface (TUI)** dashboard for `yt-dlp`. It wraps the world's most powerful media downloader in a gorgeous neon-matrix terminal aesthetic with glitch-free asynchronous downloads, live logging, and smooth micro-animations.

---

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python_3.12%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="License: MIT" />
  <img src="https://img.shields.io/badge/TUI-Textual-purple?style=for-the-badge&logo=terminal&logoColor=white" alt="Textual TUI" />
  <img src="https://img.shields.io/badge/Core-yt--dlp-red?style=for-the-badge&logo=youtube&logoColor=white" alt="yt-dlp Core" />
</p>

---

## 📸 Preview

![Neon TUI Preview](preview.png)

---

## ✨ Features

- **⚡ Asynchronous Worker Threading:** Downloads process entirely on background threads. The UI stays 100% responsive at 60 FPS.
- **🎨 Animated Neon Aesthetic:** Vibrant tagline color-pulsing transitions, active braille spin tickers, and smooth progress bar value interpolation.
- **🛠️ Smart Automated Deployment:** Double-click installers check and install `ffmpeg`, `yt-dlp`, and python requirements automatically.
- **📋 Granular Media Selection:** Select resolution (up to 4K), video codecs (H.264, VP9, AV1), audio extraction bitrates (up to 320kbps), and custom rate limits.
- **🔄 Smart Playlist Handling:** Input specific item ranges and track progress continuously across the entire playlist without resetting the progress bar.
- **🏷️ Metadata & Subtitles Embedding:** Automatically embed video subtitles, thumbnails, and tags. Remove sponsors via SponsorBlock integration.

---

## 🚀 Quick Start (Copy & Paste)

### 🪟 Windows Setup
> [!IMPORTANT]
> You must run the installer as an Administrator to set up system binaries!

1. Open **Command Prompt** or **PowerShell** as **Administrator**.
2. Run:
```cmd
git clone https://github.com/cid-moosa/yt-dlp-tui.git
cd yt-dlp-tui
install.bat
```
3. Launch the dashboard anytime later:
```cmd
tui.bat
```

### 🐧 Linux / macOS Setup
Open terminal and paste:
```bash
git clone https://github.com/cid-moosa/yt-dlp-tui.git
cd yt-dlp-tui
bash install.sh
```
Launch the dashboard anytime later:
```bash
bash tui.sh
```

---

## 🛠️ Tech Stack

- **Core Engine:** [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- **TUI Framework:** [Textual](https://github.com/Textualize/textual)
- **Terminal Rendering:** [Rich](https://github.com/Textualize/rich)
- **Media Transcoding:** [FFmpeg](https://ffmpeg.org)

---

## 📄 License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.

---

<p align="center">
  Created with ❤️ by <a href="https://github.com/cid-moosa">cid-moosa</a>
</p>
