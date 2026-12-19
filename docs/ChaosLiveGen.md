# ChaosLiveGen

Max MIDI Effect that generates notes in real time while Live's transport runs. Put it on a
MIDI track in front of an instrument and press play.

Each step of a tempo-synced `metro` advances a Henon map or a logistic map by one step,
and the value picks a note from Live's current scale (root note and scale from the
Live 12 scale settings, observed through the Live API). The map resets when the transport
starts and every `Steps` steps, so patterns repeat. Incoming MIDI is passed through.

## Parameters

| Control | Range | Default | Effect |
|---|---|---|---|
| Map | Henon or Logistic | Henon | Which map to use |
| Rate | 1/4, 1/8, 1/8T, 1/16, 1/16T, 1/32 | 1/16 | Step length |
| Reset | button | | Restart the map now |
| Henon a | 1 to 1.5 | 1.4 | Henon map parameter |
| Logistic r | 2.5 to 4 | 3.7 | Logistic map parameter, chaotic above about 3.57 |
| Octave | 0 to 7 | 3 | Lowest octave of the notes |
| Range | 1 to 4 | 1 | Number of octaves the notes span |
| Steps | 1 to 64 | 16 | Steps before the pattern restarts |
| Gate | 0.05 to 2 | 0.8 | Note length as a fraction of a step |
| Velocity | 1 to 127 | 100 | Note velocity |
| Density | 0 to 1 | 1 | Chance that a step plays a note |

## Known issues

- With Logistic r at 4 the map goes to 1 and then stays at 0: one high note, then only the
  lowest until the pattern restarts.
- Density picks steps at random, so below 1 the rhythm changes on each repeat.
- The Henon map does not reach the ends of the note range, so with Range at 2 or more the top
  and bottom notes never play.
- The same map gives a different melody here than in the MIDI Tools, because the values are
  scaled to notes differently.

## Editing

`tools/build_chaos_live_gen.py` generates the `.amxd`. Do not edit it in Max, because the
next build would overwrite the changes: edit the layout in the script and re-run it.
