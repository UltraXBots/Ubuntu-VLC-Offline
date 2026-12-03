#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ARCH="${1:?Usage: build-appimage.sh amd64|arm64}"
OUT="${2:-$ROOT/dist}"
APPDIR="$OUT/VLC-Offline-Setup.AppDir"

rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin" "$APPDIR/usr/share/vlc-offline-setup/repo" "$APPDIR/usr/share/applications" "$APPDIR/usr/share/icons/hicolor/256x256/apps"

cp "$ROOT/dist/repo/"*.deb "$APPDIR/usr/share/vlc-offline-setup/repo/"
cp "$ROOT/dist/repo/Packages.gz" "$APPDIR/usr/share/vlc-offline-setup/repo/"
install -m 755 "$ROOT/scripts/install-vlc.sh" "$APPDIR/usr/bin/install-vlc.sh"
install -m 755 "$ROOT/dist/installer" "$APPDIR/usr/bin/vlc-offline-setup"

cat > "$APPDIR/AppRun" <<'APPRUN'
#!/usr/bin/env bash
HERE="$(dirname "$(readlink -f "$0")")"
export APPDIR="$HERE"
exec "$HERE/usr/bin/vlc-offline-setup" "$@"
APPRUN
chmod +x "$APPDIR/AppRun"

cat > "$APPDIR/vlc-offline-setup.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=VLC Offline Setup
Comment=Install VLC Media Player offline
Exec=AppRun
Icon=vlc-offline-setup
Categories=AudioVideo;Player;
Terminal=false
DESKTOP
cp "$APPDIR/vlc-offline-setup.desktop" "$APPDIR/usr/share/applications/"
cat > "$APPDIR/usr/share/icons/hicolor/256x256/apps/vlc-offline-setup.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
 <rect x="8" y="8" width="240" height="240" rx="48" fill="#20242d"/>
 <path d="M128 34 75 202h106L128 34Z" fill="#ff8c24"/>
 <path d="M92 149h72l-8 25h-56z" fill="#fff"/>
 <path d="M64 199h128v20H64z" rx="8" fill="#ff8c24"/>
</svg>
SVG
cat > "$APPDIR/vlc-offline-setup.svg" <<'SVG'
<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">
 <rect x="8" y="8" width="240" height="240" rx="48" fill="#20242d"/>
 <path d="M128 34 75 202h106L128 34Z" fill="#ff8c24"/>
 <path d="M92 149h72l-8 25h-56z" fill="#fff"/>
 <path d="M64 199h128v20H64z" fill="#ff8c24"/>
</svg>
SVG

APPIMAGE_ARCH="$ARCH"
if [[ "$ARCH" == "amd64" ]]; then APPIMAGE_ARCH="x86_64"; else APPIMAGE_ARCH="aarch64"; fi
TOOL="$OUT/appimagetool-${APPIMAGE_ARCH}.AppImage"
if [[ ! -x "$TOOL" ]]; then
  curl -fL "https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-${APPIMAGE_ARCH}.AppImage" -o "$TOOL"
  chmod +x "$TOOL"
fi
export ARCH
export APPIMAGE_EXTRACT_AND_RUN=1
"$TOOL" "$APPDIR" "$OUT/VLC-Offline-Setup-${ARCH}.AppImage"
chmod +x "$OUT/VLC-Offline-Setup-${ARCH}.AppImage"
