# Abelton-Max-Stuff

Max for Live devices that make notes and beats from chaotic maps. They need Live 12 and
Max 9, and started from this tutorial:
https://adammurray.link/max-for-live/v8-in-live/getting-started/

## Devices

| Device | Type | What it does | Edit the `.amxd` in |
|---|---|---|---|
| [HenonGenScale](docs/HenonGenScale.md) | MIDI Tool (generator) | Melody in the clip's scale from a Henon map | Max |
| [LogGenScale](docs/LogGenScale.md) | MIDI Tool (generator) | Melody in the clip's scale from a logistic map | Max |
| [LogGenBeat](docs/LogGenBeat.md) | MIDI Tool (generator) | Four-note beat from four logistic maps | Max |
| [ChaosLiveGen](docs/ChaosLiveGen.md) | Max MIDI Effect | Plays notes live while the transport runs | `tools/build_chaos_live_gen.py` |

MIDI Tools write notes into a clip once. The MIDI Effect plays notes in real time.

## Installing (macOS)

    tools/install_devices.sh ["path/to/User Library"]

Copies the devices into Live's User Library, by default `~/Music/Ableton/User Library`.
Run it again after every `git pull` or edit. Live's browser skips symlinked folders, so
the devices have to be real copies.

**Do not edit the installed copies in Max.** The next install replaces them. Edit the files
in this repo, then run the script again. It stops without copying anything if an installed
file has been changed.

On other systems, copy the contents of `User Library/` into your own. Each `.amxd` needs
its `.js` file and the `src` folder next to it.

## Folders

| Folder | Contents |
|---|---|
| `User Library/` | Only what Live loads, laid out like Live's User Library |
| `shared/` | Map and scale maths used by every device |
| `docs/` | One page per device, and images |
| `tools/` | Install, sync and build scripts |

`include()` paths are relative to the device, so each device folder has its own copy of the
shared code in `src/`. Edit `shared/`, then run `python3 tools/sync_shared.py`.
