# game-clip-renamer

A modern desktop GUI tool that automatically renames OBS game recording files (`.mp4` + `.inputlog.jsonl` pairs) using a clean, structured naming convention.

---

## 🎮 Naming Convention

```
FirstNameLastInitial_GameName[Instance#].ext
```

**Example** — Full name `Earl Gabriel Bargo`:

| Clip | Video | JSON Log |
|---|---|---|
| 1st Minecraft clip | `EarlB_Minecraft[1].mp4` | `EarlB_Minecraft[1].inputlog.jsonl` |
| 2nd Minecraft clip | `EarlB_Minecraft[2].mp4` | `EarlB_Minecraft[2].inputlog.jsonl` |
| 1st Valorant clip | `EarlB_Valorant[1].mp4` | `EarlB_Valorant[1].inputlog.jsonl` |

---

## 📂 Output Folder Structure

After renaming, files are automatically organized into subfolders:

```
📁 YourRecordingsFolder/
├── 📁 video/
│   ├── EarlB_Minecraft[1].mp4
│   └── EarlB_Minecraft[2].mp4
└── 📁 json/
    ├── EarlB_Minecraft[1].inputlog.jsonl
    └── EarlB_Minecraft[2].inputlog.jsonl
```

---

## ✨ Features

- 🌙 **Dark-themed modern GUI** built with CustomTkinter
- 📋 **Preview table** — see new filenames before renaming
- ⌨️ **Editable game name per clip** — mixed games in one folder supported
- ⚡ **Quick Fill** — assign the same game to all clips at once
- 🔢 **Smart auto-increment** — continues from the highest existing `[N]` across sessions
- 🗂️ **Automatic subfolder sorting** — `video/` and `json/` created automatically
- ✅ **Per-row status** — Done / Error / Skipped shown live

---

## 🚀 Getting Started

### Requirements
- Python 3.10+
- CustomTkinter

### Installation & Run

**Option 1 — Double-click launcher (Windows):**
```
Double-click setup_and_run.bat
```
This installs dependencies and launches the app automatically.

**Option 2 — Manual:**
```bash
pip install customtkinter
python main.py
```

---

## 🖥️ How to Use

1. **Enter your full name** (e.g. `Earl Gabriel Bargo`) → prefix is auto-generated (`EarlB`)
2. **Browse** to your recordings folder
3. Click **Scan Folder** — all `.mp4` + `.inputlog.jsonl` pairs are detected
4. **Type the game name** next to each clip (or use Quick Fill for all at once)
5. Click **▶ Start Rename** — files are renamed and sorted instantly

---

## 📁 Project Structure

```
game-clip-renamer/
├── main.py              # Entry point
├── renamer.py           # Core rename logic (pure functions)
├── gui.py               # CustomTkinter GUI
├── setup_and_run.bat    # One-click Windows launcher
└── requirements.txt     # Dependencies
```

---

## 📄 License

MIT License — free to use and modify.
