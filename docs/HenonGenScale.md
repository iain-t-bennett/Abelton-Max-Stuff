# HenonGenScale

MIDI Tool that uses the x variable of a
[Henon map](https://en.wikipedia.org/wiki/H%C3%A9non_map) to write a sequence of notes
within a scale.

![The HenonGenScale patch in Max](images/HenonGenScale.png)

## Parameters

| Dial | Range | Default | Effect |
|---|---|---|---|
| `def_a` | 1 to 1.5 | 1.4 | Lower values tend to periodic, higher to aperiodic |
| `def_octave` | 1 to 6 | 3 | Octave of the notes |
| `def_maxstep` | 1 to 64 | 16 | Steps before the pattern restarts |
| `def_durrat` | 1 to 8 | 1 | Note length, in grid steps |
| `def_fillrat` | 1 to 8 | 1 | Distance between notes, in grid steps |

The root note, scale, grid size and time selection come from the clip.

## Editing

Open this repo's `HenonGenScale.amxd` in Max, not the installed copy.
