# HK SUB STYLER

A lightweight offline subtitle styling utility for Linux and Windows. Converts SRT subtitles into styled ASS files and can restyle existing ASS files. Includes a graphical interface and command-line mode.

**Developer by kyal yaung min lay**

## Features

- Five presets: Anime Fansub, Premium Hentai, Cinematic, Neon / Glow, Romance / Soft.
- GUI and CLI in one Python application.
- Offline operation; no account, API key, or network connection required.
- Converts standard `.srt` subtitle cues into a complete `.ass` file with the selected preset.
- Changes style properties in existing ASS style sections.
- Dialogue text, event timestamps, speaker names, karaoke tags and event lines are not rewritten.
- Exports to a new file by default.
- Optional in-place editing creates a timestamped .bak backup first.

## Requirements

- Python 3.10 or newer.
- Linux GUI: Tkinter (Debian/Ubuntu: sudo apt install python3-tk).
- Windows: install Python from python.org and enable the Tcl/Tk option in the installer.
- Recommended font: Noto Sans. The selected font must be installed on the computer for consistent rendering.

No third-party Python packages are required.

## Linux

Run the GUI:

    chmod +x run_linux.sh
    ./run_linux.sh

Or directly:

    python3 hk_sub_styler.py

Install Tkinter on Debian/Ubuntu if needed:

    sudo apt update
    sudo apt install python3-tk fonts-noto-core

## Windows

Double-click run_windows.bat to open the GUI.

Or open Command Prompt in this folder:

    py hk_sub_styler.py

Install a Noto Sans font if the subtitle renderer does not have it.

## Command-line usage

List presets:

    python3 hk_sub_styler.py --list-presets

Apply a preset and create a separate output file:

    python3 hk_sub_styler.py input.ass --preset "Anime Fansub"

Convert SRT to a styled ASS file:

    python3 hk_sub_styler.py input.srt --preset "Anime Fansub" --output output.ass

Restyle an existing ASS file:

    python3 hk_sub_styler.py input.ass --preset "Cinematic" --output output.ass

Overwrite input only after creating a backup:

    python3 hk_sub_styler.py input.ass --preset "Romance / Soft" --in-place

On Windows, replace python3 with py if required.

## Important notes

- For SRT input, subtitle text and cue timings are carried into ASS Dialogue events; the SRT source is never overwritten. The output is always `.ass`.
- For ASS input, the tool edits Style records under [V4+ Styles] or [V4 Styles].
- Inline override tags inside dialogue (for example font, size, colour, or positioning overrides) can take precedence over style definitions. Those tags are intentionally preserved, so check the rendered result in your subtitle player.
- Always review the output in your target subtitle renderer before publishing.
- Keep a copy of important source subtitle files.

## License

No license has been added yet. All rights reserved by default.
