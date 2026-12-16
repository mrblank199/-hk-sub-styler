#!/usr/bin/env bash
set -euo pipefail
VERSION="1.0.0"
ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
mkdir -p "$ROOT/DEBIAN" "$ROOT/usr/share/hk-sub-styler" "$ROOT/usr/bin" "$ROOT/usr/share/applications" dist
install -m 0644 hk_sub_styler.py "$ROOT/usr/share/hk-sub-styler/hk_sub_styler.py"
cat > "$ROOT/DEBIAN/control" <<'CONTROL'
Package: hk-sub-styler
Version: 1.0.0
Section: utils
Priority: optional
Architecture: all
Depends: python3 (>= 3.10), python3-tk
Recommends: fonts-noto-core
Maintainer: kyal yaung min lay
Description: Offline ASS subtitle style editor
 HK SUB STYLER styles ASS subtitle style records using five presets.
 Includes graphical and command-line interfaces.
CONTROL
cat > "$ROOT/usr/bin/hk-sub-styler" <<'LAUNCHER'
#!/bin/sh
exec python3 /usr/share/hk-sub-styler/hk_sub_styler.py "$@"
LAUNCHER
chmod 0755 "$ROOT/usr/bin/hk-sub-styler"
cat > "$ROOT/usr/share/applications/hk-sub-styler.desktop" <<'DESKTOP'
[Desktop Entry]
Name=HK SUB STYLER
Comment=Offline ASS subtitle style editor
Exec=hk-sub-styler
Terminal=false
Type=Application
Categories=AudioVideo;Video;
DESKTOP
dpkg-deb --root-owner-group --build "$ROOT" "dist/hk-sub-styler_1.0.0_all.deb"
dpkg-deb --info "dist/hk-sub-styler_1.0.0_all.deb"
