#!/usr/bin/env python3
"""Build ChaosLiveGen.amxd (a Max MIDI Effect) from a description in code.

The .amxd format is a small binary header followed by the Max patcher JSON
(null terminated). Re-run this script after editing the patch layout:

    python3 tools/build_chaos_live_gen.py
"""
import json
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "User Library", "Presets", "MIDI Effects", "Max MIDI Effect")
OUT = os.path.join(OUT_DIR, "ChaosLiveGen.amxd")
JS_NAME = "ChaosLiveGen.js"
V8 = "v8_AA"

boxes = []
lines = []
params = {}
_n = [0]


def _id():
    _n[0] += 1
    return f"obj-{_n[0]}"


def obj(text, rect, inlets, outlets, outlettype=None, **extra):
    oid = _id()
    box = {
        "id": oid,
        "maxclass": "newobj",
        "numinlets": inlets,
        "numoutlets": outlets,
        "patching_rect": rect,
        "text": text,
    }
    if outlets:
        box["outlettype"] = outlettype or [""] * outlets
    box.update(extra)
    boxes.append({"box": box})
    return oid


def message(text, rect):
    oid = _id()
    boxes.append({"box": {
        "id": oid, "maxclass": "message", "numinlets": 2, "numoutlets": 1,
        "outlettype": [""], "patching_rect": rect, "text": text,
    }})
    return oid


def comment(text, rect, prect):
    oid = _id()
    boxes.append({"box": {
        "id": oid, "maxclass": "live.comment", "numinlets": 1, "numoutlets": 0,
        "patching_rect": rect, "presentation": 1, "presentation_rect": prect,
        "text": text, "textjustification": 1,
    }})
    return oid


def param_box(maxclass, name, rect, prect, valueof, numoutlets, outlettype, **extra):
    oid = _id()
    box = {
        "id": oid,
        "maxclass": maxclass,
        "numinlets": 1,
        "numoutlets": numoutlets,
        "outlettype": outlettype,
        "parameter_enable": 1,
        "patching_rect": rect,
        "presentation": 1,
        "presentation_rect": prect,
        "saved_attribute_attributes": {"valueof": dict(
            parameter_longname=name, parameter_shortname=name, **valueof)},
        "varname": name,
    }
    box.update(extra)
    boxes.append({"box": box})
    params[oid] = [name, name, 0]
    return oid


def dial(name, attr, lo, hi, init, is_float, x, px, py):
    return param_box(
        "live.dial", name, [x, 20.0, 44.0, 48.0], [px, py, 44.0, 48.0],
        {
            "parameter_initial": [init],
            "parameter_initial_enable": 1,
            "parameter_mmin": float(lo),
            "parameter_mmax": float(hi),
            "parameter_modmode": 3 if is_float else 4,
            "parameter_type": 0 if is_float else 1,
            "parameter_unitstyle": 1 if is_float else 0,
        },
        2, ["", "float"], param_connect=f"{V8}::{attr}",
    )


def connect(src, src_out, dst, dst_in):
    lines.append({"patchline": {"source": [src, src_out], "destination": [dst, dst_in]}})


# --- controls ---------------------------------------------------------------
mode_tab = param_box(
    "live.tab", "Map", [20.0, 90.0, 100.0, 20.0], [8.0, 8.0, 100.0, 18.0],
    {"parameter_enum": ["Henon", "Logistic"], "parameter_mmax": 1,
     "parameter_initial": [0], "parameter_initial_enable": 1, "parameter_type": 2},
    3, ["", "", "float"], num_lines_patching=1, num_lines_presentation=1,
)
rate_menu = param_box(
    "live.menu", "Rate", [140.0, 90.0, 60.0, 15.0], [8.0, 32.0, 60.0, 15.0],
    {"parameter_enum": ["1/4", "1/8", "1/8T", "1/16", "1/16T", "1/32"],
     "parameter_mmax": 5, "parameter_initial": [3], "parameter_initial_enable": 1,
     "parameter_type": 2},
    3, ["", "", "float"],
)
reset_btn = param_box(
    "live.button", "Reset", [220.0, 90.0, 15.0, 15.0], [88.0, 32.0, 15.0, 15.0],
    {"parameter_enum": ["off", "on"], "parameter_mmax": 1, "parameter_type": 2},
    1, [""],
)
comment("reset", [240.0, 90.0, 40.0, 18.0], [74.0, 48.0, 44.0, 18.0])

dials = [
    ("Henon a", "def_a", 1.0, 1.5, 1.4, True),
    ("Logistic r", "def_r", 2.5, 4.0, 3.7, True),
    ("Octave", "def_octave", 0, 7, 3, False),
    ("Range", "def_range", 1, 4, 1, False),
    ("Steps", "def_maxstep", 1, 64, 16, False),
    ("Gate", "def_gate", 0.05, 2.0, 0.8, True),
    ("Velocity", "def_velocity", 1, 127, 100, False),
    ("Density", "def_density", 0.0, 1.0, 1.0, True),
]
for i, (name, attr, lo, hi, init, is_float) in enumerate(dials):
    row, col = divmod(i, 4)
    dial(name, attr, lo, hi, init, is_float,
         20.0 + 55.0 * i, 124.0 + 52.0 * col, 8.0 + 72.0 * row)

# --- logic ------------------------------------------------------------------
thisdevice = obj("live.thisdevice", [20.0, 140.0, 85.0, 20.0], 1, 3, ["bang", "int", "int"])
init_msg = message("init", [20.0, 170.0, 30.0, 20.0])
metro = obj("metro 16n @quantize 16n @active 1", [200.0, 170.0, 180.0, 20.0], 2, 1, ["bang"])
prep_mode = obj("prepend mode", [20.0, 200.0, 75.0, 20.0], 1, 1)
prep_rate = obj("prepend rate", [110.0, 200.0, 70.0, 20.0], 1, 1)
reset_msg = message("reset", [200.0, 200.0, 40.0, 20.0])

v8 = obj(f"v8 {JS_NAME}", [20.0, 240.0, 120.0, 20.0], 1, 2, ["", ""],
         filename=JS_NAME, varname=V8,
         saved_object_attributes={"parameter_enable": 0},
         textfile={"filename": JS_NAME, "flags": 0, "embed": 0, "autowatch": 1})

makenote = obj("makenote 100 100", [20.0, 280.0, 95.0, 20.0], 3, 2, ["float", "float"])
pack = obj("pack 0 0", [20.0, 310.0, 50.0, 20.0], 2, 1)
midiformat = obj("midiformat", [20.0, 340.0, 60.0, 20.0], 7, 1, ["int"])
midiin = obj("midiin", [200.0, 310.0, 40.0, 20.0], 1, 1, ["int"])
midiout = obj("midiout", [20.0, 380.0, 50.0, 20.0], 1, 0)

connect(thisdevice, 0, init_msg, 0)
connect(init_msg, 0, v8, 0)
connect(mode_tab, 0, prep_mode, 0)
connect(prep_mode, 0, v8, 0)
connect(rate_menu, 0, prep_rate, 0)
connect(prep_rate, 0, v8, 0)
connect(reset_btn, 0, reset_msg, 0)
connect(reset_msg, 0, v8, 0)
connect(metro, 0, v8, 0)
connect(v8, 1, metro, 0)
connect(v8, 0, makenote, 0)
connect(makenote, 0, pack, 0)
connect(makenote, 1, pack, 1)
connect(pack, 0, midiformat, 0)
connect(midiformat, 0, midiout, 0)
connect(midiin, 0, midiout, 0)  # pass incoming MIDI through

# --- patcher ----------------------------------------------------------------
params["parameterbanks"] = {"0": {
    "index": 0, "name": "",
    "parameters": [d[0] for d in dials],
    "buttons": ["-"] * 8,
}}
params["inherited_shortname"] = 1

patcher = {"patcher": {
    "fileversion": 1,
    "appversion": {"major": 9, "minor": 1, "revision": 4,
                   "architecture": "x64", "modernui": 1},
    "classnamespace": "box",
    "rect": [100.0, 100.0, 640.0, 480.0],
    "openrect": [0.0, 0.0, 340.0, 169.0],
    "openrectmode": 0,
    "openinpresentation": 1,
    "default_fontsize": 10.0,
    "default_fontname": "Arial Bold",
    "gridsize": [8.0, 8.0],
    "boxanimatetime": 500,
    "boxes": boxes,
    "lines": lines,
    "parameters": params,
    "latency": 0,
    "is_mpe": 0,
    "external_mpe_tuning_enabled": 0,
    "minimum_live_version": "",
    "minimum_max_version": "",
    "platform_compatibility": 0,
    "project": {
        "version": 1,
        "creationdate": 3590052493,
        "modificationdate": 3590052493,
        "viewrect": [25.0, 124.0, 300.0, 500.0],
        "autoorganize": 1,
        "hideprojectwindow": 1,
        "showdependencies": 1,
        "autolocalize": 0,
        "contents": {"patchers": {}},
        "layout": {},
        "searchpath": {},
        "detailsvisible": 0,
        "amxdtype": struct.unpack(">I", b"mmmm")[0],  # MIDI Effect
        "readonly": 0,
        "devpathtype": 0,
        "devpath": ".",
        "sortmode": 0,
        "viewmode": 0,
        "includepackages": 0,
    },
    "autosave": 0,
    "oscreceiveudpport": 0,
}}

body = json.dumps(patcher, indent=4).encode() + b"\x00"
header = (b"ampf" + struct.pack("<I", 4) + b"mmmm"
          + b"meta" + struct.pack("<I", 4) + struct.pack("<I", 1)
          + b"ptch" + struct.pack("<I", len(body)))
with open(OUT, "wb") as f:
    f.write(header + body)
print(f"wrote {OUT} ({len(header) + len(body)} bytes)")
