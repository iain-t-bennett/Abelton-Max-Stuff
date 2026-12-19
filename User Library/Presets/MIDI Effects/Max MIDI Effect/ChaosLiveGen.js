include("./src/ChaosMaths.js");
include("./src/ChaosStepClass.js");

// Real-time chaotic note generator (Max MIDI Effect).
// Receives a bang on every transport step from a tempo-synced metro,
// advances a Henon or logistic map and plays a note from Live's
// current scale.
//
// outlet 0: "pitch velocity duration_ms" lists to makenote, or "flush"
// outlet 1: messages for the metro (interval / quantize)

outlets = 2;

// config for the M4L patch

def_a = 1.4;
def_r = 3.7;
def_octave = 3;
def_range = 1;
def_maxstep = 16;
def_gate = 0.8;
def_velocity = 100;
def_density = 1;

declareattribute("def_a", { type: "float", min: 1, max: 1.5, default: 1.4 });
declareattribute("def_r", { type: "float", min: 2.5, max: 4, default: 3.7 });
declareattribute("def_octave", { type: "long", min: 0, max: 7, default: 3 });
declareattribute("def_range", { type: "long", min: 1, max: 4, default: 1 });
declareattribute("def_maxstep", { type: "long", min: 1, max: 64, default: 16 });
declareattribute("def_gate", { type: "float", min: 0.05, max: 2, default: 0.8 });
declareattribute("def_velocity", { type: "long", min: 1, max: 127, default: 100 });
declareattribute("def_density", { type: "float", min: 0, max: 1, default: 1 });

// step lengths, in beats, for the Rate menu
const RATES = [
  { name: "4n", beats: 1 },
  { name: "8n", beats: 0.5 },
  { name: "8nt", beats: 1 / 3 },
  { name: "16n", beats: 0.25 },
  { name: "16nt", beats: 1 / 6 },
  { name: "32n", beats: 0.125 },
];

const stepper = new ChaosStepper();
let rateIndex = 3;
let tempo = 120;
let playing = false;
let rootNote = 0;
let intervals = [0, 2, 4, 5, 7, 9, 11];
const observers = [];

// Called by live.thisdevice once the Live API is available.
function init() {
  observers.length = 0;
  observers.push(observe("tempo", (v) => { tempo = v[0]; }));
  observers.push(observe("root_note", (v) => { rootNote = v[0]; }));
  observers.push(observe("scale_intervals", (v) => {
    if (v.length > 0) intervals = v;
  }));
  observers.push(observe("is_playing", (v) => {
    const now = v[0] === 1;
    if (now && !playing) stepper.reset();
    if (!now && playing) outlet(0, "flush");
    playing = now;
  }));
  sendRate();
}

function observe(prop, onChange) {
  const api = new LiveAPI((args) => {
    // args: [property, value...]
    if (args[0] === prop) onChange(args.slice(1));
  }, "live_set");
  api.property = prop;
  return api;
}

function mode(m) {
  stepper.mode = m ? 1 : 0;
  stepper.reset();
}

function rate(i) {
  rateIndex = Math.max(0, Math.min(RATES.length - 1, Math.floor(i)));
  sendRate();
}

function sendRate() {
  const r = RATES[rateIndex].name;
  outlet(1, "interval", r);
  outlet(1, "quantize", r);
}

function reset() {
  stepper.reset();
}

// one transport step
function bang() {
  stepper.a = def_a;
  stepper.r = def_r;
  stepper.maxstep = def_maxstep;

  const value = stepper.next();
  if (Math.random() >= def_density) return;

  const pitch = pickScaleNote(value, rootNote, intervals, def_octave, def_range);
  const stepMs = (60000 / tempo) * RATES[rateIndex].beats;
  const duration = Math.max(1, stepMs * def_gate);
  outlet(0, pitch, def_velocity, duration);
}
