#!/usr/bin/env python3
"""HK SUB STYLER - cross-platform ASS subtitle style editor.
Developer by kyal yaung min lay
"""
from __future__ import annotations
import argparse
import csv
import io
import os
import re
import zlib
import shutil
import sys
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import tkinter.font as tkfont

APP_NAME = "HK SUB STYLER"
DEVELOPER = "Developer by kyal yaung min lay"

PRESETS = {
    "Anime Fansub": {
        "Fontname": "Noto Sans", "Fontsize": "56",
        "PrimaryColour": "&H00FFFFFF", "SecondaryColour": "&H0000D7FF",
        "OutlineColour": "&H00090912", "BackColour": "&H90000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "3.2", "Shadow": "1.8", "Alignment": "2",
        "MarginL": "58", "MarginR": "58", "MarginV": "42", "Encoding": "1",
    },
    "Anime Premium": {
        "Fontname": "Noto Sans", "Fontsize": "54",
        "PrimaryColour": "&H00F8F8FF", "SecondaryColour": "&H0000C8FF",
        "OutlineColour": "&H00110B20", "BackColour": "&H99000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "2.8", "Shadow": "1.4", "Alignment": "2",
        "MarginL": "64", "MarginR": "64", "MarginV": "44", "Encoding": "1",
    },
    "Anime Vibrant": {
        "Fontname": "Noto Sans", "Fontsize": "55",
        "PrimaryColour": "&H00FFFFFF", "SecondaryColour": "&H00FFFF66",
        "OutlineColour": "&H00200A30", "BackColour": "&H90000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "3.4", "Shadow": "1.8", "Alignment": "2",
        "MarginL": "54", "MarginR": "54", "MarginV": "40", "Encoding": "1",
    },
    "Anime Soft": {
        "Fontname": "Noto Sans", "Fontsize": "53",
        "PrimaryColour": "&H00F8F4FF", "SecondaryColour": "&H00D9B8FF",
        "OutlineColour": "&H00251A32", "BackColour": "&H88000000",
        "Bold": "0", "Italic": "0", "BorderStyle": "1",
        "Outline": "2.4", "Shadow": "1.2", "Alignment": "2",
        "MarginL": "66", "MarginR": "66", "MarginV": "46", "Encoding": "1",
    },
    "Anime Classic": {
        "Fontname": "Arial", "Fontsize": "52",
        "PrimaryColour": "&H00FFFFFF", "SecondaryColour": "&H0000FFFF",
        "OutlineColour": "&H00000000", "BackColour": "&H80000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "3.0", "Shadow": "1.2", "Alignment": "2",
        "MarginL": "55", "MarginR": "55", "MarginV": "38", "Encoding": "1",
    },
    "Premium Hentai": {
        "Fontname": "Noto Sans",
        "Fontsize": "52",
        "PrimaryColour": "&H00F5F5FF",
        "SecondaryColour": "&H0000BFFF",
        "OutlineColour": "&H00100A18",
        "BackColour": "&H90000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "2.6", "Shadow": "1.2", "Alignment": "2",
        "MarginL": "64", "MarginR": "64", "MarginV": "42", "Encoding": "1",
    },
    "Cinematic": {
        "Fontname": "Noto Sans",
        "Fontsize": "48",
        "PrimaryColour": "&H00F2F2F2",
        "SecondaryColour": "&H0000D7FF",
        "OutlineColour": "&H00101010",
        "BackColour": "&H80000000",
        "Bold": "0", "Italic": "0", "BorderStyle": "1",
        "Outline": "2.0", "Shadow": "1.0", "Alignment": "2",
        "MarginL": "80", "MarginR": "80", "MarginV": "48", "Encoding": "1",
    },
    "Neon / Glow": {
        "Fontname": "Noto Sans",
        "Fontsize": "52",
        "PrimaryColour": "&H00FFFFFF",
        "SecondaryColour": "&H00FF00FF",
        "OutlineColour": "&H00A00060",
        "BackColour": "&H90000000",
        "Bold": "-1", "Italic": "0", "BorderStyle": "1",
        "Outline": "3.5", "Shadow": "2.5", "Alignment": "2",
        "MarginL": "55", "MarginR": "55", "MarginV": "40", "Encoding": "1",
    },
    "Romance / Soft": {
        "Fontname": "Noto Sans",
        "Fontsize": "50",
        "PrimaryColour": "&H00F8F0FF",
        "SecondaryColour": "&H00D9B8FF",
        "OutlineColour": "&H00302040",
        "BackColour": "&H70000000",
        "Bold": "0", "Italic": "0", "BorderStyle": "1",
        "Outline": "2.2", "Shadow": "1.0", "Alignment": "2",
        "MarginL": "60", "MarginR": "60", "MarginV": "42", "Encoding": "1",
    },
}

STYLE_SECTIONS = {"[V4+ Styles]", "[V4 Styles]"}

def read_text(path: Path):
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw.decode("utf-8-sig"), "utf-8-sig"
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return raw.decode(enc), enc
        except UnicodeDecodeError:
            pass
    raise UnicodeError("Unsupported subtitle text encoding")

SPEAKER_COLORS = [
    "00D7FF", "00A5FF", "00E68A", "FF80C0",
    "B080FF", "40D0D0", "6090FF", "FFB060",
    "80DFFF", "D0A0FF", "60E0A0", "FF9090",
]
ENGLISH_SPEAKER_RE = re.compile(r"^[A-Za-z][A-Za-z0-9 _.'’\\-]{0,29}$")

def colorize_english_speakers(text: str):
    """Colorize dialogue lines whose ASS Name field is an English speaker name."""
    lines = text.splitlines(keepends=True)
    in_events = False
    event_format = None
    output = []
    colored = set()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_events = stripped.lower() == "[events]"
            event_format = None
            output.append(line)
            continue
        if in_events and stripped.lower().startswith("format:"):
            event_format = [x.strip() for x in stripped.split(":", 1)[1].split(",")]
            output.append(line)
            continue
        if in_events and stripped.lower().startswith("dialogue:") and event_format:
            prefix, record = line.split(":", 1)
            fields = record.split(",", len(event_format) - 1)
            if len(fields) == len(event_format):
                indexes = {name.lower(): i for i, name in enumerate(event_format)}
                ni, ti = indexes.get("name"), indexes.get("text")
                if ni is not None and ti is not None:
                    speaker = fields[ni].strip()
                    if ENGLISH_SPEAKER_RE.fullmatch(speaker):
                        color = SPEAKER_COLORS[zlib.crc32(speaker.casefold().encode("utf-8")) % len(SPEAKER_COLORS)]
                        body = fields[ti]
                        pos = 0
                        while body.startswith("{\\", pos):
                            end = body.find("}", pos + 2)
                            if end < 0:
                                break
                            pos = end + 1
                        body = body[:pos] + "{\\\\c&H" + color + "&}" + body[pos:]
                        fields[ti] = body
                        line = prefix + ":" + ",".join(fields)
                        colored.add(speaker)
        output.append(line)
    return "".join(output), len(colored)

def style_ass_text(text: str, preset_name: str, auto_speaker_colors: bool = True, font_name: str | None = None):
    if preset_name not in PRESETS:
        raise ValueError(f"Unknown preset: {preset_name}")
    style = PRESETS[preset_name]
    lines = text.splitlines(keepends=True)
    in_style_section = False
    current_format = None
    changed = 0
    output = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            in_style_section = stripped in STYLE_SECTIONS
            current_format = None
            output.append(line)
            continue
        if in_style_section and stripped.lower().startswith("format:"):
            current_format = [x.strip() for x in stripped.split(":", 1)[1].split(",")]
            output.append(line)
            continue
        if in_style_section and stripped.lower().startswith("style:"):
            if not current_format:
                output.append(line)
                continue
            ending = "\r\n" if line.endswith("\r\n") else "\n" if line.endswith("\n") else "\r" if line.endswith("\r") else ""
            body = line[:-len(ending)] if ending else line
            prefix, record = body.split(":", 1)
            try:
                values = next(csv.reader([record], skipinitialspace=True))
            except (csv.Error, StopIteration):
                output.append(line)
                continue
            if len(values) != len(current_format):
                output.append(line)
                continue
            for idx, field in enumerate(current_format):
                if field in style:
                    values[idx] = style[field]
                if field == "Fontname" and font_name:
                    values[idx] = font_name
            stream = io.StringIO()
            csv.writer(stream, lineterminator="").writerow(values)
            output.append(prefix + ": " + stream.getvalue() + ending)
            changed += 1
            continue
        output.append(line)
    if changed == 0:
        raise ValueError("No valid Style records found in [V4+ Styles] or [V4 Styles].")
    styled = "".join(output)
    if auto_speaker_colors:
        styled, _ = colorize_english_speakers(styled)
    return styled, changed

def output_path_for(source: Path, output: str | None, in_place: bool):
    if in_place:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = source.with_name(source.name + f".{stamp}.bak")
        shutil.copy2(source, backup)
        return source, backup
    if output:
        dest = Path(output).expanduser()
    else:
        dest = source.with_name(source.stem + ".styled" + source.suffix)
    if dest.resolve() == source.resolve():
        raise ValueError("Output path matches input. Use --in-place to overwrite with a backup.")
    return dest, None

def process_file(input_file: str, preset: str, output: str | None = None, in_place: bool = False,
                 auto_speaker_colors: bool = True, font_name: str | None = None):
    source = Path(input_file).expanduser()
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    if source.suffix.lower() != ".ass":
        raise ValueError("Only .ass subtitle files are supported.")
    text, encoding = read_text(source)
    updated, count = style_ass_text(text, preset, auto_speaker_colors, font_name)
    dest, backup = output_path_for(source, output, in_place)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding=encoding, newline="") as f:
        f.write(updated)
    return dest, count, backup

class App:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("700x580")
        self.root.minsize(570, 510)
        self.root.configure(bg="#111318")
        self.input_var = tk.StringVar()
        self.output_var = tk.StringVar()
        self.preset_var = tk.StringVar(value="Anime Fansub")
        self.font_families = self._get_installed_fonts()
        initial_font = "Noto Sans" if "Noto Sans" in self.font_families else (self.font_families[0] if self.font_families else "Arial")
        self.font_var = tk.StringVar(value=initial_font)
        self.inplace_var = tk.BooleanVar(value=False)
        self.speaker_colors_var = tk.BooleanVar(value=True)
        self.status_var = tk.StringVar(value="Choose an ASS file to begin.")
        self._build()

    def _build(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TLabel", background="#111318", foreground="#eeeeF2", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=8)
        style.configure("TCombobox", padding=6)
        outer = tk.Frame(self.root, bg="#111318", padx=26, pady=22)
        outer.pack(fill="both", expand=True)
        tk.Label(outer, text=APP_NAME, bg="#111318", fg="#ffffff",
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(outer, text="Cross-platform ASS subtitle style presets",
                 bg="#111318", fg="#9da3b4", font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 18))
        self._file_row(outer, "Input .ass", self.input_var, self.pick_input)
        self._file_row(outer, "Output file", self.output_var, self.pick_output)
        tk.Label(outer, text="Style preset", bg="#111318", fg="#eeeeF2",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(15, 5))
        combo = ttk.Combobox(outer, textvariable=self.preset_var, values=list(PRESETS), state="readonly")
        combo.pack(fill="x")
        tk.Label(outer, text="Installed fonts on this PC", bg="#111318", fg="#eeeeF2",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 5))
        font_row = tk.Frame(outer, bg="#111318")
        font_row.pack(fill="x")
        self.font_combo = ttk.Combobox(font_row, textvariable=self.font_var,
            values=self.font_families, state="readonly")
        self.font_combo.pack(side="left", fill="x", expand=True)
        tk.Button(font_row, text="Refresh", command=self.refresh_fonts, bg="#303747", fg="white",
                  activebackground="#414c61", relief="flat", padx=14).pack(side="left", padx=(8, 0))
        self.font_preview = tk.Label(outer, text="Anime Subtitle Preview — မြန်မာစာ English",
            bg="#202430", fg="#ffffff", padx=10, pady=9, anchor="w")
        self.font_preview.pack(fill="x", pady=(6, 0))
        self.font_combo.bind("<<ComboboxSelected>>", self.preview_font)
        tk.Label(outer, text="Only fonts installed on this PC are listed. Install a font first, then press Refresh.",
                 bg="#111318", fg="#8f98aa", font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 0))
        tk.Checkbutton(outer, text="Auto color English speaker names (each character gets a distinct color)",
                       variable=self.speaker_colors_var, bg="#111318", fg="#eeeeF2",
                       activebackground="#111318", activeforeground="#ffffff",
                       selectcolor="#242936", font=("Segoe UI", 9)).pack(anchor="w", pady=(12, 4))
        tk.Checkbutton(outer, text="Overwrite input file (create timestamped .bak backup)",
                       variable=self.inplace_var, bg="#111318", fg="#eeeeF2",
                       activebackground="#111318", activeforeground="#ffffff",
                       selectcolor="#242936", font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 12))
        tk.Button(outer, text="APPLY STYLE  →", command=self.apply, bg="#7c4dff",
                  fg="white", activebackground="#6840d8", activeforeground="white",
                  relief="flat", font=("Segoe UI", 11, "bold"), padx=18, pady=11).pack(fill="x", pady=(4, 12))
        tk.Label(outer, textvariable=self.status_var, bg="#111318", fg="#aeb5c5",
                 wraplength=640, justify="left").pack(anchor="w", pady=(4, 12))
        tk.Label(outer, text=DEVELOPER, bg="#111318", fg="#777f91",
                 font=("Segoe UI", 9)).pack(side="bottom", anchor="w")

    def _get_installed_fonts(self):
        try:
            return sorted(set(tkfont.families(self.root)), key=str.casefold)
        except tk.TclError:
            return []

    def refresh_fonts(self):
        self.font_families = self._get_installed_fonts()
        self.font_combo.configure(values=self.font_families)
        if self.font_families and self.font_var.get() not in self.font_families:
            self.font_var.set(self.font_families[0])
        self.preview_font()
        self.status_var.set(f"Found {len(self.font_families)} installed font families on this PC.")

    def preview_font(self, _event=None):
        family = self.font_var.get().strip()
        if family:
            try:
                self.font_preview.configure(font=(family, 14))
            except tk.TclError:
                self.font_preview.configure(font=("TkDefaultFont", 12))

    def _file_row(self, parent, label, variable, command):
        tk.Label(parent, text=label, bg="#111318", fg="#eeeeF2",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(5, 5))
        row = tk.Frame(parent, bg="#111318")
        row.pack(fill="x")
        tk.Entry(row, textvariable=variable, bg="#202430", fg="#ffffff",
                 insertbackground="#ffffff", relief="flat", font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, ipady=8)
        tk.Button(row, text="Browse", command=command, bg="#303747", fg="white",
                  activebackground="#414c61", relief="flat", padx=14).pack(side="left", padx=(8, 0))

    def pick_input(self):
        p = filedialog.askopenfilename(filetypes=[("ASS subtitles", "*.ass"), ("All files", "*.*")])
        if p:
            self.input_var.set(p)
            if not self.output_var.get():
                path = Path(p)
                self.output_var.set(str(path.with_name(path.stem + ".styled" + path.suffix)))

    def pick_output(self):
        p = filedialog.asksaveasfilename(defaultextension=".ass", filetypes=[("ASS subtitles", "*.ass")])
        if p:
            self.output_var.set(p)

    def apply(self):
        try:
            if not self.input_var.get():
                raise ValueError("Please select an input ASS file.")
            dest, count, backup = process_file(
                self.input_var.get(), self.preset_var.get(),
                output=self.output_var.get() or None,
                in_place=self.inplace_var.get(),
                auto_speaker_colors=self.speaker_colors_var.get(),
                font_name=self.font_var.get().strip() or None)
            msg = f"Success: updated {count} style(s). Saved to: {dest}"
            if backup:
                msg += f" Backup: {backup}"
            self.status_var.set(msg)
            messagebox.showinfo(APP_NAME, msg)
        except Exception as exc:
            self.status_var.set(f"Error: {exc}")
            messagebox.showerror(APP_NAME, str(exc))

def main():
    parser = argparse.ArgumentParser(description=APP_NAME + " - style ASS subtitles")
    parser.add_argument("input", nargs="?", help="Input .ass file")
    parser.add_argument("-p", "--preset", choices=list(PRESETS), default="Anime Fansub")
    parser.add_argument("-o", "--output", help="Output .ass path (default: name.styled.ass)")
    parser.add_argument("--font", help="Override ASS font name (must be installed on playback device)")
    parser.add_argument("--in-place", action="store_true", help="Overwrite input after making timestamped .bak backup")
    parser.add_argument("--no-speaker-colors", action="store_true", help="Disable automatic English speaker-name colors")
    parser.add_argument("--list-presets", action="store_true", help="List available presets")
    args = parser.parse_args()
    if args.list_presets:
        print("\n".join(PRESETS))
        return 0
    if args.input:
        try:
            dest, count, backup = process_file(args.input, args.preset, args.output, args.in_place,
                                               auto_speaker_colors=not args.no_speaker_colors,
                                               font_name=args.font)
            print(f"Done: {count} style(s) updated -> {dest}")
            if backup:
                print(f"Backup: {backup}")
            return 0
        except Exception as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 1
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        print("GUI could not start. Install Tkinter (Linux: python3-tk).", file=sys.stderr)
        print(f"Details: {exc}", file=sys.stderr)
        return 2
    App(root)
    root.mainloop()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
