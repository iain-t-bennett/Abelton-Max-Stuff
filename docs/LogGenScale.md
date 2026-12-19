# LogGenScale

MIDI Tool that uses a [logistic map](https://en.wikipedia.org/wiki/Logistic_map) to write a
sequence of notes within a scale.

## Parameters

| Dial | Range | Default | Effect |
|---|---|---|---|
| `def_r` | 0 to 4 | 3 | Map parameter, chaotic above about 3.57 |
| `def_x0` | 0 to 1 | 0.5 | Start value of the map |
| `def_octave` | 1 to 6 | 3 | Octave of the notes |
| `def_maxstep` | 1 to 64 | 16 | Steps before the pattern restarts |
| `def_durrat` | 1 to 8 | 1 | Note length, in grid steps |
| `def_fillrat` | 1 to 8 | 1 | Distance between notes, in grid steps |

The root note, scale, grid size and time selection come from the clip.

## Known issues

- With `def_r` at 4 and `def_x0` at 0.5, the map goes to 1 and then stays at 0: one high
  note, then only the lowest. Change either dial slightly to avoid it.
- With `def_x0` at 0 or 1, or `def_r` at 1 or below, the notes settle on the lowest one.

## Editing

Open this repo's `LogGenScale.amxd` in Max, not the installed copy.
