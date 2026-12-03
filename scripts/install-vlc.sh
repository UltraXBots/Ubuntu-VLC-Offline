#!/usr/bin/env bash
set -euo pipefail

REPO="${1:?Usage: install-vlc.sh /path/to/offline/repo}"
if [[ ! -f "$REPO/Packages.gz" ]]; then
  echo "Offline package index not found: $REPO/Packages.gz"
  exit 2
fi

ARCH="$(dpkg --print-architecture)"
case "$ARCH" in
  amd64|arm64) ;;
  *) echo "Unsupported architecture: $ARCH"; exit 3 ;;
esac

TMP="$(mktemp -d /tmp/vlc-offline-apt.XXXXXX)"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

mkdir -p "$TMP/lists/partial" "$TMP/archives/partial"
printf 'deb [trusted=yes] file:%s ./\n' "$REPO" > "$TMP/sources.list"

APT_OPTS=(
  -o "Dir::Etc::sourcelist=$TMP/sources.list"
  -o "Dir::Etc::sourceparts=-"
  -o "Dir::State::lists=$TMP/lists"
  -o "Dir::Cache::archives=$TMP/archives"
  -o "Dir::Cache::pkgcache=$TMP/pkgcache.bin"
  -o "Dir::Cache::srcpkgcache=$TMP/srcpkgcache.bin"
  -o "APT::Get::List-Cleanup=0"
  -o "Acquire::Languages=none"
  -o "Acquire::Retries=0"
)

echo "Refreshing package information from the bundled local repository…"
apt-get "${APT_OPTS[@]}" update

echo "Installing VLC from the local repository (network downloads disabled)…"
apt-get "${APT_OPTS[@]}" --no-download install -y vlc

echo "VLC offline installation completed."
