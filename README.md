# 🤖 Z95: launcher (v2.0)

**Z95: Expansion Kit** is a complete modernization suite, dual-engine launcher, and modding toolkit built on top of the open-source **Zod Engine** for the 1996 classic real-time strategy game **Z** (by The Bitmap Brothers).

---

## ✨ Key Features

### 🎙️ Full Localization & Voice Dubbing
* **7 Supported Languages:** Full UI, combat reports, and editors available in **English (`EN`), Portuguese (`PT-BR`), Spanish (`ES`), German (`DE`), Russian (`RU`), French (`FR`), and Italian (`IT`)**.
* **Localized Robot Voices:** In-game unit chatter, tactical alerts, and iconic robot reactions adapted by language.
* **Remastered Cutscenes:** All story videos (`.MP4` at `640x400`) translated and organized per language.

### ⚙️ Isolated Dual-Engine Architecture
Switch seamlessly between two engines with a single click:
* **Classic Engine (`SDL 1.2`):** 100% faithful to the original 1996 physics, timing, and mechanics.
* **Modern Engine (`SDL3 v0.5.2`):** Enhanced rendering with **Auto Widescreen**, **Bilinear Smoothing (Y)**, **CRT Scanlines**, **1996 Mouse Mode**, and automatic active-monitor placement.

### 🗺️ Balanced Skirmish Map Generator (`+Map`)
* **Modular Sector Remixing:** Extracts real `32x32` terrain sectors from all 57 official campaign maps across every planet (`Desert`, `Arctic`, `Jungle`, `Volcanic`, `City`).
* **Fair & Symmetric:** North/South mirrored layouts, custom sizes up to **`200x200`**, automatic multi-tile bridges over rivers, dedicated tactical radars, and support for **1v1, 1v1v1, and 1v1v1v1** matches.

### 🛠️ Native Modding & Customization Suite
* **Z95 Map Editor Pro:** Native `.map` binary editor featuring smart **Auto-Tile** (roads & water), **Drag-Extend** (`1–10` tiles), **Random Brush**, **Terrain Prefabs/Stamps**, Copy/Paste/Mirror, and tactical map validation (*Linting*).
* **Visual Mechanics Editor (`Params`):** Safely customize unit stats, building timers, and combat rules, or switch between built-in presets (*MS-DOS 1996*, *SDL 1.2*, *SDL3 Original*).
* **UI & Post-Battle Scenes Designer:** Visual drag-and-drop editors for launcher themes (`ui_layout.json`) and Victory/Defeat/Retreat screens (`scenes_layout.json`).

### 🎖️ Dynamic Military Rank System & Combat Archive
* Rank thresholds scale dynamically based on **map dimensions**, **sector count**, and **number of enemy bots**, complete with an interactive rank guide and persistent commander career records.

---

## 🚀 Running from Source (Development)

### Requirements
* **OS:** Windows 10 / 11 (64-bit)
* **Python:** Python 3.12+
* **Dependencies:** `customtkinter`, `pygame`, `pillow`, `opencv-python`, `imageio-ffmpeg`

### Launch Command
```bash
cd source_dev
python z95_launcher.py
```

---

## 📦 Standalone Release (Windows)
For players who want the ready-to-play installer (including engines, remastered cutscenes, localized audio, and all 57 official maps), download the latest release package:
* **[Download Z95: Expansion Kit v2.0 Setup (451.5 MB)](https://mega.nz)**

---

## 🙏 Credits & Acknowledgments
* **Launcher, Map Generator, Editors & Localization Suite:** Rafael Favorito Miyahira
* **Zod Engine (SDL 1.2 & SDL3 v0.5.2):** Mike Nigh, Bartosz Fenski (`fenio/zod`), and the open-source Zod community.
* **Original Game *Z* (1996):** The Bitmap Brothers.
