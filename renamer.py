"""
renamer.py
Core rename logic for OBS Recording Renamer.
No GUI code here — pure functions only.
"""

import re
from pathlib import Path


def parse_name(full_name: str) -> str:
    """
    Parse a full name into a FirstNameLastInitial prefix.

    Examples:
        'Earl Gabriel Bargo' -> 'EarlB'
        'John Doe'           -> 'JohnD'
        'Madonna'            -> 'Madonna'
    """
    parts = full_name.strip().split()
    if not parts:
        return ""
    first = parts[0]
    last_initial = parts[-1][0].upper() if len(parts) > 1 else ""
    return f"{first}{last_initial}"


def sanitize_game(game_name: str) -> str:
    """
    Strip all characters that aren't letters or digits from a game name.

    Examples:
        'Cyberpunk 2077'  -> 'Cyberpunk2077'
        'Call of Duty: MW' -> 'CallofDutyMW'
        'Minecraft'        -> 'Minecraft'
    """
    return re.sub(r"[^A-Za-z0-9]", "", game_name)


def scan_folder(folder_path: str) -> list:
    """
    Scan a folder for .mp4 files and their paired .inputlog.jsonl files.

    Pairing rule:
        '2026-06-12 09-25-22.mp4'
        '2026-06-12 09-25-22.inputlog.jsonl'   <- same timestamp stem

    Returns:
        List of dicts sorted chronologically by filename:
        [
            {
                "video": Path(...),
                "jsonl": Path(...) or None,
                "stem":  "2026-06-12 09-25-22",
            },
            ...
        ]
    """
    folder = Path(folder_path)
    mp4_files = sorted(folder.glob("*.mp4"))

    pairs = []
    for mp4 in mp4_files:
        stem = mp4.stem  # e.g. "2026-06-12 09-25-22"
        jsonl_candidate = folder / f"{stem}.inputlog.jsonl"
        pairs.append(
            {
                "video": mp4,
                "jsonl": jsonl_candidate if jsonl_candidate.exists() else None,
                "stem": stem,
            }
        )
    return pairs


def get_max_instance(folder_path: str, prefix: str, game: str) -> int:
    """
    Find the highest existing instance number [N] for a given prefix+game
    combo across the video/ subfolder AND the main folder.

    - Case-insensitive match so 'Minecraft' and 'minecraft' are treated the same.
    - Checks both locations so nothing is missed.
    - Returns 0 if no existing files found (next instance will be [1]).
    """
    root = Path(folder_path)
    sanitized = sanitize_game(game)
    # Case-insensitive flag so typing varies won't reset the counter
    pattern = re.compile(
        rf"^{re.escape(prefix)}_{re.escape(sanitized)}\[(\d+)\]\.mp4$",
        re.IGNORECASE,
    )
    max_n = 0

    # Check the video/ subfolder (where renamed files are stored)
    video_dir = root / "video"
    if video_dir.exists():
        for f in video_dir.iterdir():
            if f.is_file():
                m = pattern.match(f.name)
                if m:
                    max_n = max(max_n, int(m.group(1)))

    # Also check the main folder (safety net for partially renamed sessions)
    for f in root.iterdir():
        if f.is_file():
            m = pattern.match(f.name)
            if m:
                max_n = max(max_n, int(m.group(1)))

    return max_n



def rename_pair(video_path: Path, jsonl_path, new_base: str) -> tuple:
    """
    Rename a video file and its paired JSONL file to new_base,
    placing them in 'video' and 'json' subfolders respectively.

    Args:
        video_path:  Path to the .mp4 file.
        jsonl_path:  Path to the .inputlog.jsonl file, or None.
        new_base:    New stem without extension, e.g. 'EarlB_Minecraft[1]'.

    Returns:
        (new_video_path, new_jsonl_path)  — new_jsonl_path is None if no JSONL.

    Raises:
        OSError / FileExistsError if rename fails.
    """
    parent = video_path.parent
    
    # Create video and json folders if they don't exist
    videos_dir = parent / "video"
    videos_dir.mkdir(parents=True, exist_ok=True)
    
    new_video = videos_dir / f"{new_base}.mp4"
    video_path.rename(new_video)

    new_jsonl = None
    if jsonl_path is not None and jsonl_path.exists():
        json_dir = parent / "json"
        json_dir.mkdir(parents=True, exist_ok=True)
        new_jsonl = json_dir / f"{new_base}.inputlog.jsonl"
        jsonl_path.rename(new_jsonl)

    return new_video, new_jsonl
