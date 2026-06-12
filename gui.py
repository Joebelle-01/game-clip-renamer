"""
gui.py
Modern dark-themed GUI for OBS Recording Renamer.
Built with CustomTkinter.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from pathlib import Path

from renamer import (
    parse_name,
    sanitize_game,
    scan_folder,
    get_max_instance,
    rename_pair,
)

# ── Theme ──────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Colour palette
C_BG        = "#0d0d1a"   # window background
C_CARD      = "#13132b"   # settings card
C_SURFACE   = "#1a1a35"   # row even
C_SURFACE2  = "#111126"   # row odd
C_HEADER    = "#0a0a1f"   # top bar / bottom bar
C_BORDER    = "#2d2d5e"   # entry border
C_INPUT_BG  = "#0d0d1a"   # entry background
C_ACCENT    = "#7c3aed"   # purple accent
C_ACCENT2   = "#6d28d9"   # purple hover
C_BLUE      = "#1e40af"   # secondary button
C_BLUE2     = "#1d4ed8"   # secondary hover
C_TEXT      = "#e2e8f0"   # primary text
C_MUTED     = "#64748b"   # muted text
C_PURPLE_LT = "#a78bfa"   # light purple (labels)
C_GREEN     = "#34d399"   # success
C_RED       = "#f87171"   # error
C_YELLOW    = "#fbbf24"   # warning / skipped


class RenamerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("OBS Recording Renamer")
        self.geometry("1020x680")
        self.minsize(860, 560)
        self.configure(fg_color=C_BG)

        # State
        self.pairs: list[dict] = []
        self.row_widgets: list[dict] = []
        # Persists across multiple Start Rename clicks in the same session.
        # Resets when the user scans a new/different folder.
        self.game_counters: dict[str, int] = {}

        self._build_ui()

    # ── UI Construction ────────────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_settings()
        self._build_table_header_bar()
        self._build_col_headers()
        self._build_scroll_area()
        self._build_action_bar()

    def _build_header(self):
        bar = ctk.CTkFrame(self, fg_color=C_HEADER, corner_radius=0, height=58)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        ctk.CTkLabel(
            bar,
            text="🎮   OBS Recording Renamer",
            font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
            text_color=C_PURPLE_LT,
        ).pack(side="left", padx=24)

        ctk.CTkLabel(
            bar,
            text="Rename your clips & keylog pairs in one click",
            font=ctk.CTkFont(size=12),
            text_color=C_MUTED,
        ).pack(side="left", padx=(0, 0))

    def _build_settings(self):
        card = ctk.CTkFrame(self, fg_color=C_CARD, corner_radius=10)
        card.pack(fill="x", padx=16, pady=(12, 6))

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=12)

        # ── Row 1: Full Name ──────────────────────────────────────
        row1 = ctk.CTkFrame(inner, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 8))

        ctk.CTkLabel(
            row1, text="Full Name:", width=90, anchor="w",
            font=ctk.CTkFont(size=13), text_color=C_MUTED,
        ).pack(side="left")

        self.name_entry = ctk.CTkEntry(
            row1,
            placeholder_text="e.g.  Earl Gabriel Bargo",
            width=300, height=36,
            font=ctk.CTkFont(size=13),
            fg_color=C_INPUT_BG, border_color=C_BORDER,
            text_color=C_TEXT,
        )
        self.name_entry.pack(side="left", padx=(8, 16))
        self.name_entry.bind("<KeyRelease>", self._on_name_change)

        self.prefix_badge = ctk.CTkLabel(
            row1, text="Prefix: —",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=C_MUTED,
        )
        self.prefix_badge.pack(side="left")

        # ── Row 2: Folder ─────────────────────────────────────────
        row2 = ctk.CTkFrame(inner, fg_color="transparent")
        row2.pack(fill="x")

        ctk.CTkLabel(
            row2, text="Folder:", width=90, anchor="w",
            font=ctk.CTkFont(size=13), text_color=C_MUTED,
        ).pack(side="left")

        self.folder_var = tk.StringVar()
        self.folder_entry = ctk.CTkEntry(
            row2,
            textvariable=self.folder_var,
            placeholder_text="Select the folder that contains your recordings…",
            width=400, height=36,
            font=ctk.CTkFont(size=12),
            fg_color=C_INPUT_BG, border_color=C_BORDER,
            text_color=C_TEXT, state="readonly",
        )
        self.folder_entry.pack(side="left", padx=(8, 8))

        ctk.CTkButton(
            row2, text="Browse", width=90, height=36,
            fg_color=C_BLUE, hover_color=C_BLUE2,
            font=ctk.CTkFont(size=13),
            command=self._browse_folder,
        ).pack(side="left", padx=(0, 8))

        self.scan_btn = ctk.CTkButton(
            row2, text="🔍  Scan Folder", width=140, height=36,
            fg_color=C_SURFACE, hover_color=C_BORDER,
            border_width=1, border_color=C_BORDER,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=C_TEXT,
            command=self._scan_folder,
        )
        self.scan_btn.pack(side="left")

    def _build_table_header_bar(self):
        """The bar above the column headers with clip count and fill-all helper."""
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=16, pady=(8, 2))

        self.clip_count_label = ctk.CTkLabel(
            bar, text="No clips scanned yet — select a folder and click Scan.",
            font=ctk.CTkFont(size=12), text_color=C_MUTED,
        )
        self.clip_count_label.pack(side="left")

        # Fill-all helper (right-aligned)
        self.fill_btn = ctk.CTkButton(
            bar, text="Fill All →", width=90, height=30,
            fg_color=C_SURFACE, hover_color=C_BORDER,
            border_width=1, border_color=C_BORDER,
            font=ctk.CTkFont(size=12), text_color=C_TEXT,
            command=self._fill_all_game,
        )
        self.fill_btn.pack(side="right")

        self.fill_entry = ctk.CTkEntry(
            bar,
            placeholder_text="Game name for all rows…",
            width=190, height=30,
            font=ctk.CTkFont(size=12),
            fg_color=C_INPUT_BG, border_color=C_BORDER,
            text_color=C_TEXT,
        )
        self.fill_entry.pack(side="right", padx=(0, 6))

        ctk.CTkLabel(
            bar, text="Quick fill:",
            font=ctk.CTkFont(size=12), text_color=C_MUTED,
        ).pack(side="right", padx=(0, 6))

    def _build_col_headers(self):
        """Fixed column header row."""
        hdr = ctk.CTkFrame(self, fg_color=C_SURFACE, corner_radius=6, height=32)
        hdr.pack(fill="x", padx=16, pady=(0, 2))
        hdr.pack_propagate(False)

        cols = [
            ("#",              42,  "center"),
            ("Original Filename",  310, "w"),
            ("JSONL",          58,  "center"),
            ("Game Name",      210, "w"),
            ("New Name Preview", 270, "w"),
            ("Status",         90,  "center"),
        ]
        for text, width, anchor in cols:
            ctk.CTkLabel(
                hdr, text=text, width=width, anchor=anchor,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=C_PURPLE_LT,
            ).pack(side="left", padx=(10 if text == "#" else 4, 4), pady=4)

    def _build_scroll_area(self):
        self.rows_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=C_BG,
            corner_radius=8,
            scrollbar_button_color=C_BORDER,
            scrollbar_button_hover_color=C_ACCENT,
        )
        self.rows_frame.pack(fill="both", expand=True, padx=16, pady=(0, 6))

        # Placeholder shown before first scan
        self.placeholder = ctk.CTkLabel(
            self.rows_frame,
            text="📂   Scan a folder to see your recording clips here.",
            font=ctk.CTkFont(size=14),
            text_color=C_MUTED,
        )
        self.placeholder.pack(pady=60)

    def _build_action_bar(self):
        bar = ctk.CTkFrame(self, fg_color=C_HEADER, corner_radius=0, height=58)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            bar, text="Ready.",
            font=ctk.CTkFont(size=12), text_color=C_MUTED,
        )
        self.status_label.pack(side="left", padx=20)

        self.rename_btn = ctk.CTkButton(
            bar,
            text="▶   Start Rename",
            width=170, height=40,
            fg_color=C_ACCENT, hover_color=C_ACCENT2,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="white",
            command=self._start_rename,
        )
        self.rename_btn.pack(side="right", padx=20, pady=9)

    # ── Event Handlers ─────────────────────────────────────────────────────────

    def _on_name_change(self, _event=None):
        name = self.name_entry.get().strip()
        if name:
            prefix = parse_name(name)
            self.prefix_badge.configure(
                text=f"Prefix:  {prefix}", text_color=C_PURPLE_LT
            )
        else:
            self.prefix_badge.configure(text="Prefix: —", text_color=C_MUTED)
        # Refresh all row previews
        for i in range(len(self.row_widgets)):
            self._refresh_preview(i)

    def _browse_folder(self):
        folder = filedialog.askdirectory(title="Select Recordings Folder")
        if folder:
            self.folder_var.set(folder)

    def _scan_folder(self):
        folder = self.folder_var.get().strip()
        if not folder:
            messagebox.showwarning(
                "No Folder Selected",
                "Please browse and select a recordings folder first.",
            )
            return

        self.pairs = scan_folder(folder)
        self.game_counters = {}  # Reset counter whenever user rescans a folder
        self._populate_rows()

        count = len(self.pairs)
        if count == 0:
            self.clip_count_label.configure(
                text="No .mp4 files found in that folder.", text_color=C_RED
            )
        else:
            jsonl_count = sum(1 for p in self.pairs if p["jsonl"])
            self.clip_count_label.configure(
                text=f"{count} clip{'s' if count != 1 else ''} found  •  "
                     f"{jsonl_count} paired JSONL files",
                text_color=C_GREEN,
            )
        self.status_label.configure(text="Ready.", text_color=C_MUTED)

    def _populate_rows(self):
        # Clear previous rows
        for w in self.rows_frame.winfo_children():
            w.destroy()
        self.row_widgets = []

        if not self.pairs:
            ctk.CTkLabel(
                self.rows_frame,
                text="📂   No .mp4 files found in this folder.",
                font=ctk.CTkFont(size=14),
                text_color=C_RED,
            ).pack(pady=60)
            return

        for i, pair in enumerate(self.pairs):
            self._add_row(i, pair)

    def _add_row(self, idx: int, pair: dict):
        bg = C_SURFACE if idx % 2 == 0 else C_SURFACE2

        row = ctk.CTkFrame(
            self.rows_frame, fg_color=bg, corner_radius=6, height=42
        )
        row.pack(fill="x", pady=1, padx=2)
        row.pack_propagate(False)

        # ── # ──
        ctk.CTkLabel(
            row, text=str(idx + 1), width=42, anchor="center",
            font=ctk.CTkFont(size=12), text_color=C_MUTED,
        ).pack(side="left", padx=(10, 4))

        # ── Original filename ──
        stem = pair["stem"]
        display_stem = stem if len(stem) <= 26 else stem[:23] + "…"
        ctk.CTkLabel(
            row, text=display_stem, width=310, anchor="w",
            font=ctk.CTkFont(size=12), text_color=C_TEXT,
        ).pack(side="left", padx=4)

        # ── JSONL status ──
        has_jsonl = pair["jsonl"] is not None
        ctk.CTkLabel(
            row,
            text="✅" if has_jsonl else "❌",
            width=58, anchor="center",
            font=ctk.CTkFont(size=14),
            text_color=C_GREEN if has_jsonl else C_RED,
        ).pack(side="left", padx=4)

        # ── Game name entry ──
        game_entry = ctk.CTkEntry(
            row,
            placeholder_text="Type game name…",
            width=210, height=30,
            font=ctk.CTkFont(size=12),
            fg_color=C_INPUT_BG, border_color=C_BORDER,
            text_color=C_TEXT,
        )
        game_entry.pack(side="left", padx=4)
        game_entry.bind(
            "<KeyRelease>", lambda _e, i=idx: self._refresh_preview(i)
        )

        # ── New name preview ──
        preview_lbl = ctk.CTkLabel(
            row, text="—", width=270, anchor="w",
            font=ctk.CTkFont(size=12), text_color=C_MUTED,
        )
        preview_lbl.pack(side="left", padx=4)

        # ── Status ──
        status_lbl = ctk.CTkLabel(
            row, text="Pending", width=90, anchor="center",
            font=ctk.CTkFont(size=11), text_color=C_MUTED,
        )
        status_lbl.pack(side="left", padx=4)

        self.row_widgets.append(
            {
                "game_entry":   game_entry,
                "preview_lbl":  preview_lbl,
                "status_lbl":   status_lbl,
            }
        )

    def _refresh_preview(self, idx: int):
        name = self.name_entry.get().strip()
        game = self.row_widgets[idx]["game_entry"].get().strip()

        if name and game:
            prefix    = parse_name(name)
            sanitized = sanitize_game(game)
            preview   = f"video/{prefix}_{sanitized}[?].mp4"
            self.row_widgets[idx]["preview_lbl"].configure(
                text=preview, text_color=C_PURPLE_LT
            )
        else:
            self.row_widgets[idx]["preview_lbl"].configure(
                text="—", text_color=C_MUTED
            )

    def _fill_all_game(self):
        game = self.fill_entry.get().strip()
        if not game:
            messagebox.showwarning(
                "Empty Game Name",
                "Type a game name in the Quick Fill box first.",
            )
            return
        for i, rw in enumerate(self.row_widgets):
            rw["game_entry"].delete(0, "end")
            rw["game_entry"].insert(0, game)
            self._refresh_preview(i)

    def _start_rename(self):
        # ── Validation ───────────────────────────────────────────
        name = self.name_entry.get().strip()
        folder = self.folder_var.get().strip()

        if not name:
            messagebox.showwarning("Missing Name", "Please enter your full name.")
            return
        if not folder:
            messagebox.showwarning("Missing Folder", "Please select a folder.")
            return
        if not self.pairs:
            messagebox.showwarning(
                "No Files", "Please scan a folder first."
            )
            return

        # Check for empty game fields
        skipped_rows = [
            i + 1
            for i, rw in enumerate(self.row_widgets)
            if not rw["game_entry"].get().strip()
        ]
        if skipped_rows:
            proceed = messagebox.askyesno(
                "Some Rows Missing Game Names",
                f"Row(s) {skipped_rows} have no game name and will be skipped.\n\n"
                "Continue renaming the rest?",
            )
            if not proceed:
                return

        # ── Execute Renames ─────────────────────────────────────────────────────────
        prefix = parse_name(name)
        success = skip = fail = 0

        for pair, rw in zip(self.pairs, self.row_widgets):
            game = rw["game_entry"].get().strip()

            if not game:
                rw["status_lbl"].configure(text="Skipped", text_color=C_YELLOW)
                skip += 1
                continue

            sanitized = sanitize_game(game)
            # Use lowercase key so 'Minecraft' and 'minecraft' are treated the same
            key = f"{prefix}_{sanitized.lower()}"

            # First time this game appears this session: check disk for existing max
            if key not in self.game_counters:
                self.game_counters[key] = get_max_instance(folder, prefix, game) + 1

            instance = self.game_counters[key]
            self.game_counters[key] += 1
            new_base = f"{prefix}_{sanitized}[{instance}]"

            try:
                new_vid, new_jsonl = rename_pair(
                    pair["video"], pair["jsonl"], new_base
                )
                # Update stale paths so a second rename attempt doesn't break
                pair["video"] = new_vid
                pair["jsonl"] = new_jsonl

                rw["status_lbl"].configure(text="✅ Done", text_color=C_GREEN)
                rw["preview_lbl"].configure(
                    text=f"video/{new_base}.mp4", text_color=C_GREEN
                )
                success += 1

            except Exception as exc:
                rw["status_lbl"].configure(text="❌ Error", text_color=C_RED)
                rw["preview_lbl"].configure(
                    text=str(exc)[:35], text_color=C_RED
                )
                fail += 1

        # ── Summary ───────────────────────────────────────────────
        parts = []
        if success:
            parts.append(f"✅ {success} renamed")
        if skip:
            parts.append(f"⏭ {skip} skipped")
        if fail:
            parts.append(f"❌ {fail} failed")

        summary = "  •  ".join(parts)
        color = C_GREEN if fail == 0 else C_YELLOW
        self.status_label.configure(text=summary, text_color=color)

        if fail == 0 and success > 0:
            messagebox.showinfo(
                "Rename Complete",
                f"Successfully renamed {success} clip{'s' if success != 1 else ''}!\n\n"
                + (f"{skip} row(s) were skipped (no game name)." if skip else ""),
            )
