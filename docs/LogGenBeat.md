# LogGenBeat

MIDI Tool that writes a beat from four
[logistic maps](https://en.wikipedia.org/wiki/Logistic_map), one per note. A note plays on
each grid step where its map is above its threshold. The maps start at 0.5 and restart
every 16 steps.

## Parameters

There are four of each dial, numbered 0 to 3.

| Dial | Range | Defaults (0 to 3) | Effect |
|---|---|---|---|
| `def_r` | 0 to 4 | 3.5, 2, 1, 4 | Map parameter, chaotic above about 3.57 |
| `def_note` | 0 to 127 | 32, 33, 34, 35 | MIDI note to play |
| `def_thresh` | 0 to 1 | 0.5 | The note plays when the map is above this |

The grid size and time selection come from the clip.

## Known issues

- The usable parameter range still needs work. With the default dials, notes 1 and 2 never
  play, because their maps never rise above 0.5.
- With `def_r` at 4 the map goes to 1 and then stays at 0, so the note plays only on the
  first step of each 16. This is the default for note 3.

## Editing

Open this repo's `LogGenBeat.amxd` in Max, not the installed copy.
