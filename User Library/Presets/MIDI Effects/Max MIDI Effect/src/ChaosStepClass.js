// Step-by-step chaotic map driver for real-time (live) generation.
// Unlike the MIDI Tool generators, which fill a whole clip at once,
// this produces one value per transport step.

class ChaosStepper {

  constructor() {
    this.mode = 0;      // 0 = Henon, 1 = Logistic
    this.a = 1.4;       // Henon parameter
    this.r = 3.7;       // Logistic parameter
    this.x0 = 0.5;      // Logistic start value
    this.maxstep = 16;  // steps before the map is reset
    this.reset();
  }

  reset() {
    this.step = 0;
    this.x = this.mode === 0 ? 0 : this.x0;
    this.y = 0;
  }

  // Advance the map one step. Returns a value normalised to 0..1.
  next() {
    if (this.step >= this.maxstep) {
      this.reset();
    }
    this.step += 1;

    if (this.mode === 0) {
      const x = 1 + this.y - this.a * this.x * this.x;
      this.y = 0.3 * this.x;
      this.x = x;
      // Henon x stays roughly within -1.3..1.3; guard against divergence
      if (!isFinite(this.x) || Math.abs(this.x) > 1e6) {
        this.x = 0;
        this.y = 0;
      }
      return Math.max(0, Math.min(1, (this.x + 1.5) / 3));
    }

    this.x = this.r * this.x * (1 - this.x);
    if (!isFinite(this.x) || this.x < 0 || this.x > 1) {
      this.x = this.x0;
    }
    return this.x;
  }
}

// Turns a normalised value into a pitch from a scale.
function pickScaleNote(value, rootNote, intervals, octave, range) {
  const scaleLen = intervals.length;
  const total = scaleLen * range;
  const idx = Math.max(0, Math.min(total - 1, Math.floor(value * total)));
  const oct = Math.floor(idx / scaleLen);
  const pitch = (1 + octave + oct) * 12 + rootNote + intervals[idx % scaleLen];
  return Math.max(0, Math.min(127, pitch));
}
