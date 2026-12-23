"""Checks the exported case: fit, closed meshes, STEP round trip. Exit code 1 on any failure."""
import itertools
import sys
from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

import enclosure as e

here = Path(__file__).resolve().parent
b = e.load(sys.argv[1] if len(sys.argv) > 1 else here / "board.json")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else here
z, parts = e.build(b)
pcb, comps = e.make_board(b)
bad = 0


def say(ok, text):
    global bad
    bad += not ok
    print("ok  " if ok else "FAIL", text)


def vol(a, c):
    r = a.intersect(c)
    return sum(s.Volume() for s in r.solids().vals()) if r.solids().size() else 0.0


solid = {"board": pcb, **comps}
# the PCB's own 3D model, if it is there: X the same, Y up from the top-left corner, Z = 0 under the board
model = Path(sys.argv[3]) if len(sys.argv) > 3 else here / "../pcb/docs/gate-remote.step"
if model.exists():
    real = cq.importers.importStep(str(model)).translate((0, b["board"]["d"], 0))
    for i, s in enumerate(real.solids().vals()):
        if s.Volume() > 0.5:
            solid[f"3D model body {i} near z {s.Center().z:.1f}"] = cq.Workplane(s)
    print("ok   using the PCB 3D model", model.name)
else:
    say(False, f"PCB 3D model not found at {model}")
usb = next(p for p in b["parts"] if p["name"] == "module_usb")
uy, uz = (usb["y0"] + usb["y1"]) / 2, b["t"] + (usb["z"] + usb["h"]) / 2
hole = next(o for o in b["openings"] if o["name"] == "usb")
inside = b["cav"][2] if hole.get("closed") else usb["x1"] + 35


def plug(end):
    return e.box(usb["x1"] + 0.1, uy - 6.25, uz - 3.5, end, uy + 6.25, uz + 3.5)


solid["way of a 12.5 x 7 mm USB plug"] = plug(inside)
for p in b["parts"]:      # makers differ, so keep slack on the sides and above
    k = next((v for n, v in b.get("slack", {}).items() if p["name"].startswith(n)), 0)
    if k:
        t = b["t"]
        solid[f'{p["name"]} with {k} mm slack'] = e.box(p["x0"] - k, p["y0"] - k, t + p["z"], p["x1"] + k, p["y1"] + k, t + p["h"] + k)
if hole.get("closed"):
    hole["closed"] = False
    cut = {"base": e.make_base(b, z), "lid": e.make_lid(b, z)}
    hole["closed"] = True
    say(all(vol(q, plug(usb["x1"] + 35)) < 1e-3 for q in cut.values()), "USB plug passes the wall once its cover is cut out")
    say(sum(vol(q, plug(usb["x1"] + 35)) for q in (parts["base"], parts["lid"])) > 20, "USB opening is closed as printed")
    say(all(q.solids().size() == 1 and q.val().isValid() for q in cut.values()), "case stays in one piece with the cover cut out")
for (n, p), (m, q) in itertools.product(parts.items(), solid.items()):
    v = vol(p, q)
    say(v < 1e-3, f"{n} clear of {m}" + ("" if v < 1e-3 else f": overlap {v:.2f} mm3")) if v >= 1e-3 else None
print("ok   case parts against", len(solid), "board bodies checked")
for (n, p), (m, q) in itertools.combinations(parts.items(), 2):
    v = vol(p, q)
    if v >= 1e-3:
        say(False, f"{n} overlaps {m}: {v:.2f} mm3")


def touches_switch(body, s):
    """True for the switch under this button: it is meant to be pressed."""
    bb = body.val().BoundingBox()
    return abs(bb.center.x - s["x"]) < 0.5 and abs(bb.center.y - s["y"]) < 0.5 and bb.zmax > b["t"] + s["top"] - 0.5


for s in b["switches"]:
    btn = parts["button_" + s["name"]]
    others = {k: v for k, v in {**parts, **solid}.items() if k not in ("button_" + s["name"], "plunger_" + s["name"]) and not touches_switch(v, s)}
    for press in (0.25, 0.5, 1.0):
        moved = btn.translate((0, 0, -press))
        for m, q in others.items():
            v = vol(moved, q)
            if v >= 1e-3:
                say(False, f"button {s['name']} pressed {press} hits {m}: {v:.2f} mm3")
    free = btn.translate((0, 0, e.PLAY - 0.02))
    say(vol(free, parts["lid"]) < 1e-3, f"button {s['name']} moves up {e.PLAY} mm freely")
    say(vol(btn.translate((0, 0, e.PLAY + 0.3)), parts["lid"]) > 1, f"button {s['name']} is then held in by its flange")
    say(e.PROUD > 1.0, f"button {s['name']} stays above the lid when pressed 1 mm")

for n, p in parts.items():
    m = trimesh.load(out / "stl" / f"{n}.stl")
    say(m.is_watertight and m.is_winding_consistent and m.body_count == 1, f"{n}.stl closed, one body")
    r = cq.importers.importStep(str(out / "step" / f"{n}.step"))
    ss = r.solids().vals()
    say(len(ss) == 1 and ss[0].isValid(), f"{n}.step opens as one valid solid")
    sv = sum(s.Volume() for s in ss)
    bb = r.val().BoundingBox()
    dim = np.abs(np.array([bb.xlen, bb.ylen, bb.zlen]) - m.extents).max()
    say(abs(sv - m.volume) / sv < 0.005 and dim < 0.05, f"{n} STL matches STEP: volume {100*(m.volume/sv-1):+.2f} %, size within {dim:.3f} mm")
    # downward faces past 45 degrees that are not on the bed
    nz, c, a = m.face_normals[:, 2], m.triangles_center[:, 2], m.area_faces
    o = (nz < -0.72) & (c > 0.05)
    print(f"     {n}: {m.extents.round(1)} mm, {m.volume/1000:.1f} cm3, flat overhang {a[o].sum():.0f} mm2")
asm = cq.importers.importStep(str(out / "step" / "case_assembled.step"))
say(asm.solids().size() == len(parts), f"case_assembled.step holds {asm.solids().size()} solids")
print("FAILED" if bad else "all checks passed")
sys.exit(bool(bad))
