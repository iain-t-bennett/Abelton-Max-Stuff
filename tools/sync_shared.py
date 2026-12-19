#!/usr/bin/env python3
"""Copy the JavaScript in shared/ into the src folder of each device folder.

Max resolves include() relative to the device, so each folder needs a copy.

    python3 tools/sync_shared.py           update the copies
    python3 tools/sync_shared.py --check   only report copies that differ
"""
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEVICE_FOLDERS = [
    ROOT / "User Library/MIDI Tools/Max Generators",
    ROOT / "User Library/Presets/MIDI Effects/Max MIDI Effect",
]


def main():
    check = "--check" in sys.argv[1:]
    stale = 0
    for source in sorted((ROOT / "shared").glob("*.js")):
        for folder in DEVICE_FOLDERS:
            copy = folder / "src" / source.name
            if copy.exists() and copy.read_bytes() == source.read_bytes():
                continue
            stale += 1
            if not check:
                copy.parent.mkdir(exist_ok=True)
                shutil.copyfile(source, copy)
            print("Out of date:" if check else "Updated:", copy.relative_to(ROOT))
    if not stale:
        print("All copies match shared/")
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main())
