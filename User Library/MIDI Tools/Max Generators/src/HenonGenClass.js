
class HenonGen {

  constructor(init_a, init_octave, init_maxstep, init_durrat, init_fillrat) {
    this.octave = init_octave;
    this.a = init_a;
    this.maxstep = init_maxstep;
    this.durrat = init_durrat;
    this.fillrat = init_fillrat;
  }  

  buildScaleNotes(scale) {
    return scale.scale_intervals.map((_, degree) =>
      ChaosMaths.scalePitch(degree, scale.root_note, scale.scale_intervals, this.octave)
    );
  }

  generateNotes({ clip, scale, grid }) {
    const notes = [];
    const scaleNotes = this.buildScaleNotes(scale);
    const lenScale = scaleNotes.length;
    let startTime = clip.time_selection_start;
    let xold = 0;
    let yold = 0;
    let step = 0;

    while (startTime < clip.time_selection_end) {
      if (step === this.maxstep) {
        step = 0;
        xold = 0;
        yold = 0;
      }

      const { x, y } = ChaosMaths.henonStep(xold, yold, this.a);
      xold = x;
      yold = y;

      const selIndex = Math.max(
        0,
        Math.min(lenScale - 1, Math.round(((x + 2) * 0.25 * lenScale)))
      );

      notes.push({
        pitch: scaleNotes[selIndex],
        start_time: startTime,
        duration: grid.interval * this.durrat,
      });

      startTime += grid.interval*this.fillrat;
      step += 1;
    }

    return notes;
  }

  
}
