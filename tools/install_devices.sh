#!/bin/bash
# Copy the devices in this repo into Ableton Live's User Library.
#
#   tools/install_devices.sh [--force] [path to User Library]
#
# The path can also be set with ABLETON_USER_LIBRARY. The default is Live's
# usual macOS location. Run this again after every git pull or edit.
#
# Real copies are needed because Live's browser index skips symlinked folders.
# Do not edit the installed copies in Max: edit the ones in this repo. If an
# installed file was changed or added since the last run, the script stops
# before copying anything. --force overwrites changed files (added files stay).

set -euo pipefail

NAME="Abelton-Max-Stuff"
NOTE="DO NOT EDIT HERE.txt"
MANIFEST=".installed.sha256"
FOLDERS=(
  "MIDI Tools/Max Generators"
  "Presets/MIDI Effects/Max MIDI Effect"
)

force=0
if [ "${1:-}" = "--force" ]; then force=1; shift; fi
library="${1:-${ABLETON_USER_LIBRARY:-$HOME/Music/Ableton/User Library}}"
repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/User Library"

[ -d "$library" ] || { echo "User Library not found: $library" >&2; exit 1; }

list_files() {  # device files under $1, as relative paths
  (cd "$1" && find . -type f ! -name .DS_Store ! -name "$NOTE" \
    ! -name "$MANIFEST" | LC_ALL=C sort)
}

# The devices' copies of shared/ must be current.
for source in "$repo/../shared"/*.js; do
  for folder in "${FOLDERS[@]}"; do
    if ! cmp -s "$source" "$repo/$folder/src/$(basename "$source")"; then
      echo "Out of date: $folder/src/$(basename "$source"). Run tools/sync_shared.py first." >&2
      exit 1
    fi
  done
done

# Check every folder first, so nothing is copied if there is a problem.
problems=0
for folder in "${FOLDERS[@]}"; do
  dest="$library/$folder/$NAME"
  [ -d "$repo/$folder" ] || { echo "Missing in repo: $folder" >&2; exit 1; }
  if [ -L "$dest" ]; then
    echo "This is a link, remove it first: $dest" >&2; exit 1
  fi
  [ -d "$dest" ] || continue
  while IFS= read -r file; do
    [ -n "$file" ] || continue
    sum="$(cd "$dest" && shasum -a 256 "$file")"
    if ! grep -qxF -- "$sum" "$dest/$MANIFEST" 2>/dev/null; then
      echo "Changed or added since the last install: $dest/${file#./}" >&2
      problems=1
    fi
  done <<< "$(list_files "$dest")"
done
if [ "$problems" = 1 ] && [ "$force" = 0 ]; then
  echo "Nothing copied. Move changes you want to keep into the repo, or use --force." >&2
  exit 1
fi

for folder in "${FOLDERS[@]}"; do
  src="$repo/$folder"
  dest="$library/$folder/$NAME"
  mkdir -p "$dest"

  # Remove files a previous run installed that are no longer in the repo.
  if [ -f "$dest/$MANIFEST" ]; then
    while IFS= read -r line; do
      file="${line:66}"
      [ -e "$src/$file" ] || rm -f "$dest/$file"
    done < "$dest/$MANIFEST"
  fi

  : > "$dest/$MANIFEST"
  while IFS= read -r file; do
    [ -n "$file" ] || continue
    mkdir -p "$(dirname "$dest/$file")"
    cp "$src/$file" "$dest/$file"
    (cd "$dest" && shasum -a 256 "$file") >> "$dest/$MANIFEST"
    echo "Installed $folder/$NAME/${file#./}"
  done <<< "$(list_files "$src")"

  cat > "$dest/$NOTE" <<TXT
Do not edit these devices in Max.
They are copies, and tools/install_devices.sh in the $NAME repo replaces them.
Edit the repo's copy, then run that script again.
TXT
done
