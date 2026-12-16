#!/usr/bin/env python3
"""HK SUB STYLER - cross-platform ASS subtitle style editor with offline AI name detection.
Developer by kyal yaung min lay
"""
from __future__ import annotations
import argparse
import csv
import io
import json
import os
import re
import zlib
import shutil
import sys
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk, colorchooser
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
# Offline AI named-entity recognition. The en_core_web_sm model is bundled
# into release builds; no network calls are made by the application.
_NLP = None
_NLP_ERROR = None

def _load_name_model():
    global _NLP, _NLP_ERROR
    if _NLP is not None:
        return _NLP
    if _NLP_ERROR is not None:
        raise RuntimeError(_NLP_ERROR)
    try:
        import en_core_web_sm
        _NLP = en_core_web_sm.load(disable=["tagger", "parser", "lemmatizer", "attribute_ruler"])
        if "ner" not in _NLP.pipe_names:
            raise RuntimeError("The offline English NER model has no NER pipeline.")
        return _NLP
    except Exception as exc:
        _NLP_ERROR = ("Offline AI model is unavailable. Install the complete HK SUB STYLER "
                      "release (which includes the English PERSON model). Details: " + str(exc))
        raise RuntimeError(_NLP_ERROR) from exc

def _names_file():
    if sys.platform == "win32":
        base = Path(os.environ.get("APPDATA", str(Path.home() / "AppData/Roaming")))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", str(Path.home() / ".config")))
    folder = base / "hk-sub-styler"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "character_names.json"

def load_character_names():
    path = _names_file()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return sorted({str(x).strip() for x in data if str(x).strip()}, key=str.casefold)
    except (OSError, ValueError, TypeError):
        pass
    return []

def save_character_names(names):
    clean = sorted({str(x).strip() for x in names if str(x).strip()}, key=str.casefold)
    _names_file().write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
    return clean

def _name_color(name: str) -> str:
    return SPEAKER_COLORS[zlib.crc32(name.casefold().encode("utf-8")) % len(SPEAKER_COLORS)]

def colorize_english_names(text: str):
    """Color AI-detected PERSON entities and manually confirmed character names.

    ASS override blocks are never passed to the NLP model or modified.
    Names are colored consistently across all dialogue lines.
    """
    nlp = _load_name_model()
    known_names = load_character_names()
    output = []
    found = set()
    parts = re.split(r"(\{[^}]*\})", text)
    for part in parts:
        if part.startswith("{") and part.endswith("}"):
            output.append(part)
            continue
        spans = []
        doc = nlp(part)
        for ent in doc.ents:
            if ent.label_ == "PERSON" and ent.text.strip():
                spans.append((ent.start_char, ent.end_char, ent.text.strip()))
        # Manually confirmed names supplement AI recognition for anime/fantasy names.
        for name in known_names:
            for match in re.finditer(r"(?<!\w)" + re.escape(name) + r"(?!\w)", part, flags=re.I):
                spans.append((match.start(), match.end(), name))
        # Resolve overlaps by preferring the longest name at the same start position.
        chosen = {}
        for a, b, name in spans:
            if a not in chosen or b > chosen[a][0]:
                chosen[a] = (b, name)
        cursor = 0
        colored = []
        for a in sorted(chosen):
            b, name = chosen[a]
            if a < cursor:
                continue
            colored.append(part[cursor:a])
            colored.append(r"{\c&H" + _name_color(name) + "&}" + part[a:b] + r"{\c}")
            found.add(name.casefold())
            cursor = b
        colored.append(part[cursor:])
        output.append("".join(colored))
    return "".join(output), len(found)

def colorize_english_speakers(text: str):
    """Backward-compatible entry point: AI-color PERSON entities in ASS Dialogue text."""
    lines = text.splitlines(keepends=True)
    in_events = False
    event_format = None
    output = []
    found = set()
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
                ti = indexes.get("text")
                if ti is not None:
                    fields[ti], count = colorize_english_names(fields[ti])
                    if count:
                        found.add("colored")
                    line = prefix + ":" + ",".join(fields)
        output.append(line)
    return "".join(output), len(found)

def style_ass_text(text: str, preset_name: str, auto_speaker_colors: bool = True, font_name: str | None = None, style_overrides: dict | None = None):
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
            name_index = next((i for i, field in enumerate(current_format) if field.strip().lower() == "name"), None)
            style_name = values[name_index].strip() if name_index is not None else ""
            custom = (style_overrides or {}).get(style_name, {})
            for idx, field in enumerate(current_format):
                if field in style:
                    values[idx] = style[field]
                if field == "Fontname" and font_name:
                    values[idx] = font_name
                if field in custom:
                    values[idx] = str(custom[field])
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


def _srt_time_to_ass(value: str) -> str:
    value = value.strip().replace(",", ".")
    match = re.fullmatch(r"(\d{2}):(\d{2}):(\d{2})\.(\d{3})", value)
    if not match:
        raise ValueError(f"Invalid SRT timestamp: {value}")
    return f"{match.group(1)}:{match.group(2)}:{match.group(3)}.{match.group(4)[:2]}"

def _srt_text_to_ass(value: str) -> str:
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = re.sub(r"<br\s*/?>", r"\N", value, flags=re.I)
    value = re.sub(r"</?i>", lambda m: r"{\i1}" if not m.group(0).startswith("</") else r"{\i0}", value, flags=re.I)
    value = re.sub(r"</?b>", lambda m: r"{\b1}" if not m.group(0).startswith("</") else r"{\b0}", value, flags=re.I)
    value = re.sub(r"</?u>", lambda m: r"{\u1}" if not m.group(0).startswith("</") else r"{\u0}", value, flags=re.I)
    value = re.sub(r"<font\s+color=[\"']?(#[0-9a-fA-F]{6})[\"']?\s*>",
                   lambda m: r"{\c&H" + m.group(1)[5:7] + m.group(1)[3:5] + m.group(1)[1:3] + "&}", value, flags=re.I)
    value = re.sub(r"</font>", r"{\c}", value, flags=re.I)
    value = re.sub(r"<[^>]+>", "", value)
    return value.replace("\n", r"\N")

def convert_srt_to_ass(text: str, preset_name: str, font_name: str | None = None,
                       auto_speaker_colors: bool = True, style_overrides: dict | None = None):
    if preset_name not in PRESETS:
        raise ValueError(f"Unknown preset: {preset_name}")
    style = dict(PRESETS[preset_name])
    if font_name:
        style["Fontname"] = font_name
    style.update((style_overrides or {}).get("Default", {}))
    style_format = ["Name", "Fontname", "Fontsize", "PrimaryColour", "SecondaryColour",
                    "OutlineColour", "BackColour", "Bold", "Italic", "Underline",
                    "StrikeOut", "ScaleX", "ScaleY", "Spacing", "Angle", "BorderStyle",
                    "Outline", "Shadow", "Alignment", "MarginL", "MarginR", "MarginV", "Encoding"]
    style_values = {"Name": "Default", "Underline": "0", "StrikeOut": "0",
                    "ScaleX": "100", "ScaleY": "100", "Spacing": "0", "Angle": "0"}
    style_values.update(style)
    style_line = "Style: " + ",".join(str(style_values.get(k, "")) for k in style_format)
    event_format = ["Layer", "Start", "End", "Style", "Name", "MarginL", "MarginR",
                    "MarginV", "Effect", "Text"]
    blocks = re.split(r"(?:\r?\n){2,}", text.strip().lstrip("\ufeff"))
    events = []
    for block in blocks:
        lines = [line for line in block.replace("\r", "").split("\n") if line.strip()]
        if not lines:
            continue
        timing_index = next((i for i, line in enumerate(lines)
                             if "-->" in line and re.search(r"\d{2}:\d{2}:\d{2}[,.]\d{3}", line)), None)
        if timing_index is None:
            continue
        timing = re.match(r"\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})", lines[timing_index])
        if not timing:
            continue
        start, end = _srt_time_to_ass(timing.group(1)), _srt_time_to_ass(timing.group(2))
        body_lines = lines[timing_index + 1:]
        if not body_lines:
            continue
        body = _srt_text_to_ass("\n".join(body_lines))
        speaker = ""
        speaker_match = re.match(r"^([A-Za-z][A-Za-z0-9 _.'’\-]{0,29}):\s+", body)
        if speaker_match:
            speaker = speaker_match.group(1).strip()
        events.append("Dialogue: 0," + start + "," + end + ",Default," + speaker +
                      ",0,0,0,," + body)
    if not events:
        raise ValueError("No valid SRT subtitle cues found. Check the file's timestamps and text.")
    header = ["[Script Info]", "Title: HK SUB STYLER converted subtitle",
              "ScriptType: v4.00+", "WrapStyle: 2", "ScaledBorderAndShadow: yes",
              "YCbCr Matrix: TV.709", "", "[V4+ Styles]",
              "Format: " + ", ".join(style_format), style_line, "",
              "[Events]", "Format: " + ", ".join(event_format)]
    result = "\n".join(header + events) + "\n"
    if auto_speaker_colors:
        result, _ = colorize_english_speakers(result)
    return result, len(events)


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
                 auto_speaker_colors: bool = True, font_name: str | None = None,
                 style_overrides: dict | None = None):
    source = Path(input_file).expanduser()
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    suffix = source.suffix.lower()
    text, encoding = read_text(source)
    if suffix == ".srt":
        if in_place:
            raise ValueError("SRT files are never overwritten. Export the styled result as a separate .ass file.")
        if output and Path(output).suffix.lower() != ".ass":
            output = str(Path(output).with_suffix(".ass"))
        updated, count = convert_srt_to_ass(text, preset, font_name, auto_speaker_colors, style_overrides)
    elif suffix == ".ass":
        updated, count = style_ass_text(text, preset, auto_speaker_colors, font_name, style_overrides)
    else:
        raise ValueError("Choose an .srt or .ass subtitle file.")
    if suffix == ".srt" and not in_place and not output:
        output = str(source.with_suffix(".ass"))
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
        self.style_overrides = {}
        self.status_var = tk.StringVar(value="Choose an SRT or ASS file to begin.")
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
        self._file_row(outer, "Input .srt / .ass", self.input_var, self.pick_input)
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
        tk.Button(outer, text="EDIT INDIVIDUAL ASS STYLES  ✎", command=self.open_style_editor,
                  bg="#303747", fg="white", activebackground="#414c61",
                  relief="flat", font=("Segoe UI", 10, "bold"), pady=9).pack(fill="x", pady=(12, 5))
        tk.Checkbutton(outer, text="Offline AI: detect and color PERSON names in subtitle text",
                       variable=self.speaker_colors_var, bg="#111318", fg="#eeeeF2",
                       activebackground="#111318", activeforeground="#ffffff",
                       selectcolor="#242936", font=("Segoe UI", 9)).pack(anchor="w", pady=(12, 4))
        tk.Button(outer, text="REVIEW / MANAGE CHARACTER NAMES", command=self.manage_character_names,
                  bg="#303747", fg="white", activebackground="#414c61",
                  relief="flat", font=("Segoe UI", 9, "bold"), pady=8).pack(fill="x", pady=(3, 8))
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


    def _read_style_records(self, path):
        source = Path(path)
        if source.suffix.lower() == ".srt":
            base = dict(PRESETS.get(self.preset_var.get(), PRESETS["Anime Fansub"]))
            base["Name"] = "Default"
            return [base]
        text, _encoding = read_text(source)
        records, in_styles, fmt = [], False, None
        for line in text.splitlines():
            st = line.strip()
            if st.startswith("[") and st.endswith("]"):
                in_styles = st in STYLE_SECTIONS
                fmt = None
            elif in_styles and st.lower().startswith("format:"):
                fmt = [x.strip() for x in st.split(":", 1)[1].split(",")]
            elif in_styles and st.lower().startswith("style:") and fmt:
                try:
                    vals = next(csv.reader([st.split(":", 1)[1].strip()], skipinitialspace=True))
                    if len(vals) == len(fmt):
                        row = dict(zip(fmt, vals))
                        if row.get("Name"):
                            records.append(row)
                except (csv.Error, StopIteration):
                    pass
        if not records:
            raise ValueError("No ASS Style records found. Choose a valid .ass file.")
        return records

    @staticmethod
    def _ass_to_hex(value):
        match = re.search(r"&H(?:[0-9A-Fa-f]{2})?([0-9A-Fa-f]{6})&?", value or "")
        if not match:
            return "#FFFFFF"
        bgr = match.group(1)
        return "#" + bgr[4:6] + bgr[2:4] + bgr[0:2]

    @staticmethod
    def _hex_to_ass(value):
        rgb = value.lstrip("#")
        return "&H00" + rgb[4:6].upper() + rgb[2:4].upper() + rgb[0:2].upper() if len(rgb) == 6 else "&H00FFFFFF"

    def open_style_editor(self):
        if not self.input_var.get():
            messagebox.showwarning(APP_NAME, "Choose an SRT or ASS input file first.")
            return
        try:
            records = self._read_style_records(self.input_var.get())
        except Exception as exc:
            messagebox.showerror(APP_NAME, str(exc))
            return
        win = tk.Toplevel(self.root)
        win.title("ASS Style Editor — HK SUB STYLER")
        win.geometry("650x570")
        win.minsize(560, 500)
        win.configure(bg="#111318")
        names = [r["Name"] for r in records]
        selected = tk.StringVar(value=names[0])
        vars_by_field = {}
        fields = [("Fontname", "Font"), ("Fontsize", "Font Size"),
                  ("PrimaryColour", "Primary Color"), ("SecondaryColour", "Secondary / Karaoke Color"),
                  ("OutlineColour", "Outline Color"), ("BackColour", "Shadow / Back Color"),
                  ("Outline", "Outline Width"), ("Shadow", "Shadow Depth")]
        tk.Label(win, text="Edit each ASS style independently", bg="#111318", fg="white",
                 font=("Segoe UI", 16, "bold")).pack(anchor="w", padx=18, pady=(16, 4))
        tk.Label(win, text="Choose Default / Main / Signs / Italic, then set its own font and colors.",
                 bg="#111318", fg="#aeb5c5", font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(0, 12))
        panel = tk.Frame(win, bg="#1b202b", padx=16, pady=14)
        panel.pack(fill="both", expand=True, padx=18, pady=4)
        tk.Label(panel, text="ASS Style name", bg="#1b202b", fg="#eeeeF2",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        style_combo = ttk.Combobox(panel, textvariable=selected, values=names, state="readonly")
        style_combo.pack(fill="x", pady=(5, 14))
        form = tk.Frame(panel, bg="#1b202b")
        form.pack(fill="both", expand=True)

        def save_current():
            name = selected.get()
            data = {}
            for field, var in vars_by_field.items():
                value = var.get().strip()
                if value:
                    if field.endswith("Colour") and not value.startswith("&H"):
                        value = self._hex_to_ass(value)
                    data[field] = value
            if data:
                self.style_overrides[name] = data
            else:
                self.style_overrides.pop(name, None)

        def load_current(_event=None):
            # Start from the selected preset, not the original ASS values.
            # Otherwise saving the editor would silently restore the old colors/fonts
            # and cancel the preset before export.
            original = next((r for r in records if r["Name"] == selected.get()), {}).copy()
            base = original.copy()
            preset = PRESETS.get(self.preset_var.get(), {})
            for field, value in preset.items():
                if field in base:
                    base[field] = value
            if self.font_var.get().strip():
                base["Fontname"] = self.font_var.get().strip()
            base.update(self.style_overrides.get(selected.get(), {}))
            for field, var in vars_by_field.items():
                value = base.get(field, "")
                var.set(self._ass_to_hex(value) if field.endswith("Colour") else str(value))

        for field, label in fields:
            line = tk.Frame(form, bg="#1b202b")
            line.pack(fill="x", pady=5)
            tk.Label(line, text=label, bg="#1b202b", fg="#eeeeF2",
                     width=25, anchor="w").pack(side="left")
            var = tk.StringVar()
            vars_by_field[field] = var
            if field == "Fontname":
                ttk.Combobox(line, textvariable=var, values=self.font_families,
                             state="readonly").pack(side="left", fill="x", expand=True)
            else:
                tk.Entry(line, textvariable=var, bg="#252c39", fg="white",
                         insertbackground="white", relief="flat").pack(side="left", fill="x", expand=True, ipady=6)
                if field.endswith("Colour"):
                    def pick_color(v=var):
                        chosen = colorchooser.askcolor(color=v.get(), parent=win, title="Choose subtitle color")[1]
                        if chosen:
                            v.set(chosen.upper())
                    tk.Button(line, text="Choose", command=pick_color, bg="#303747",
                              fg="white", relief="flat", padx=10).pack(side="left", padx=(5, 0))
        style_combo.bind("<<ComboboxSelected>>", lambda event: (save_current(), load_current()))
        load_current()
        bottom = tk.Frame(win, bg="#111318")
        bottom.pack(fill="x", padx=18, pady=14)
        def save_and_close():
            save_current()
            self.status_var.set(f"Custom settings saved for {len(self.style_overrides)} ASS style(s).")
            win.destroy()
        tk.Button(bottom, text="SAVE STYLE SETTINGS", command=save_and_close,
                  bg="#7c4dff", fg="white", relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=16, pady=10).pack(side="right")
        tk.Label(bottom, text="Changes apply only to the matching Style name.",
                 bg="#111318", fg="#9da3b4", font=("Segoe UI", 8)).pack(side="left")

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
        # Do not ask the Linux Tk font backend to instantiate the selected
        # family while the user is choosing it. Some fontconfig/Tk builds can
        # terminate the whole process when a family is unavailable or malformed.
        # Keep the selection as data for ASS export and update a safe text preview.
        family = self.font_var.get().strip()
        try:
            self.font_preview.configure(
                text=f"Selected font: {family or 'Default'}  |  မြန်မာစာ English",
                font=("TkDefaultFont", 12),
            )
        except tk.TclError:
            pass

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
        p = filedialog.askopenfilename(filetypes=[("Subtitles", "*.srt *.ass"), ("SRT subtitles", "*.srt"), ("ASS subtitles", "*.ass"), ("All files", "*.*")])
        if p:
            self.input_var.set(p)
            if not self.output_var.get():
                path = Path(p)
                self.output_var.set(str(path.with_suffix(".ass") if path.suffix.lower() == ".srt" else path.with_name(path.stem + ".styled" + path.suffix)))

    def pick_output(self):
        p = filedialog.asksaveasfilename(defaultextension=".ass", filetypes=[("ASS subtitles", "*.ass")])
        if p:
            self.output_var.set(p)

    def manage_character_names(self):
        win = tk.Toplevel(self.root)
        win.title("Character Name Dictionary — HK SUB STYLER")
        win.geometry("520x440")
        win.configure(bg="#111318")
        tk.Label(win, text="Confirmed character / person names", bg="#111318",
                 fg="white", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=16, pady=(16, 5))
        tk.Label(win, text="One name per line. These names are always colored, even if AI misses them.",
                 bg="#111318", fg="#aeb5c5", wraplength=480, justify="left").pack(anchor="w", padx=16, pady=(0, 10))
        editor = tk.Text(win, bg="#202430", fg="white", insertbackground="white",
                         relief="flat", font=("Segoe UI", 11), padx=10, pady=10)
        editor.pack(fill="both", expand=True, padx=16, pady=4)
        editor.insert("1.0", "\n".join(load_character_names()))
        def save():
            names = editor.get("1.0", "end").splitlines()
            clean = save_character_names(names)
            self.status_var.set(f"Saved {len(clean)} confirmed character name(s) for future subtitle jobs.")
            win.destroy()
        tk.Button(win, text="SAVE NAME DICTIONARY", command=save,
                  bg="#7c4dff", fg="white", relief="flat",
                  font=("Segoe UI", 10, "bold"), padx=14, pady=9).pack(anchor="e", padx=16, pady=14)

    def apply(self):
        try:
            if not self.input_var.get():
                raise ValueError("Please select an input SRT or ASS file.")
            dest, count, backup = process_file(
                self.input_var.get(), self.preset_var.get(),
                output=self.output_var.get() or None,
                in_place=self.inplace_var.get(),
                auto_speaker_colors=self.speaker_colors_var.get(),
                font_name=self.font_var.get().strip() or None,
                style_overrides=self.style_overrides)
            msg = f"Success: updated {count} style(s). Saved to: {dest}"
            if backup:
                msg += f" Backup: {backup}"
            self.status_var.set(msg)
            messagebox.showinfo(APP_NAME, msg)
        except Exception as exc:
            self.status_var.set(f"Error: {exc}")
            messagebox.showerror(APP_NAME, str(exc))

def main():
    parser = argparse.ArgumentParser(description=APP_NAME + " - convert SRT to styled ASS or style ASS subtitles")
    parser.add_argument("input", nargs="?", help="Input .srt or .ass file")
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
