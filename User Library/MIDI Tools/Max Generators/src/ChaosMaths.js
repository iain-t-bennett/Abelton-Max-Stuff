// Map and scale maths used by every device.
// Edit shared/ChaosMaths.js, not the copies in the devices' src folders, then
// run tools/sync_shared.py to update the copies.

class ChaosMaths {

  // One step of the Henon map, with b fixed at 0.3.
  static henonStep(x, y, a) {
    return { x: 1 + y - a * x * x, y: 0.3 * x };
  }

  // One step of the logistic map.
  static logisticStep(x, r) {
    return r * x * (1 - x);
  }

  // MIDI pitch of a scale degree. Degrees past the end of the scale carry on
  // into the next octave.
  static scalePitch(degree, rootNote, intervals, octave) {
    const n = intervals.length;
    const oct = octave + Math.floor(degree / n);
    return (1 + oct) * 12 + rootNote + intervals[degree % n];
  }
}
