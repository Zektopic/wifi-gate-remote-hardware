"""Parametric two-part case with three push buttons for the Wi-Fi gate remote.

All board numbers live in board.json, in the PCB's own frame (origin top-left,
X right, Y down, heights above the board's top face). load() turns them into the
modelling frame: Y up, and Z = 0 at the underside of the board.

Usage: python enclosure.py [board.json] [output folder]
"""
import json
import sys
from pathlib import Path

import cadquery as cq

# --- print and fit settings (mm) -------------------------------------------
WALL = 2.4                # side walls
FLOOR = 2.0               # base floor
ROOF = 2.0                # lid top
GAP = 0.5                 # board edge to wall
HEAD = 0.8                # air above the tallest part
LIP_T, LIP_H = 1.1, 2.0   # tongue on the base that locates the lid
FIT = 0.2                 # clearance per side, lid to tongue
SNAP = 0.45               # catch ridge on the tongue at the module end
CAV_R = 1.0               # inner corners, tight so a square module corner fits
# M2 screws, driven from below through base and board into the lid posts
POST_D = 4.2              # posts where they touch the board
FOOT_D = 7.4              # wider foot of the base posts, holds the head recess
HEAD_D, HEAD_H = 4.4, 2.0 # recess for an M2 pan head
SCREW_D = 2.4             # M2 clearance
PILOT_D = 1.7             # hole an M2 screw cuts its own thread in
PILOT_L = 8.0
PEG_D = 1.9               # printed peg used in place of a screw near the antenna
RIB = 1.2                 # ribs that tie the lid posts to the side walls
SKIN = 0.4                # plastic left over the lights
TUBE_T = 0.8              # wall of the light tubes
KNOCK = 0.8               # plastic left over a closed opening, to cut out with a knife
VENT_W, VENT_GAP = 1.8, 2.2   # cooling slots and the bars between them
# buttons
BTN_X, BTN_Y, BTN_R = 11.0, 7.6, 2.0
BTN_FIT = 0.3             # clearance per side, cap to guide
FL_X, FL_Y, FL_T = 1.2, 0.6, 1.6   # flange that keeps the cap in the case
GUIDE_T = 1.3             # guide tube wall
GUIDE_L = 2.0             # guide length below the lid's inner face
PROUD = 1.6               # cap height above the lid
REST = 0.1                # gap between cap and switch plunger at rest
PLAY = 0.4                # gap between flange and guide at rest


def load(path):
    """Read board.json and flip Y so that it points up."""
    b = json.loads(Path(path).read_text())
    d, t = b["board"]["d"], b["board"]["t"]
    b["t"] = t
    for key in ("holes", "switches", "leds", "pinholes"):
        for i in b.get(key, []):
            i["y"] = d - i["y"]
    for key in ("parts", "cutouts", "vents"):
        for i in b.get(key, []):
            i["y0"], i["y1"] = d - i["y1"], d - i["y0"]
    for o in b["openings"]:
        if o["edge"] in ("left", "right"):
            o["pos"] = d - o["pos"]
        o["z0"], o["z1"] = o["z0"] + t, o["z1"] + t
    room = b.get("side_room", {})
    b["cav"] = (-GAP - room.get("left", 0), -GAP - room.get("bottom", 0),
                b["board"]["w"] + GAP + room.get("right", 0), d + GAP + room.get("top", 0))
    return b


def cap_size(b, s):
    """Centre, width, depth and guide wall of a button cap. board.json can override them."""
    c = b.get("button", {})
    return s["x"] + c.get("dx", 0), s["y"], c.get("w", BTN_X), c.get("h", BTN_Y), c.get("flange", FL_X), c.get("guide", GUIDE_T)


def levels(b):
    """Heights shared by the parts."""
    t = b["t"]
    z = {"floor_in": -(b["under_max"] + 1.0)}
    z["floor_out"] = z["floor_in"] - FLOOR
    tallest = max(p["h"] for p in b["parts"])
    btn = max((s["top"] for s in b["switches"]), default=0) + REST + FL_T + PLAY + GUIDE_L
    z["roof_in"] = t + max(tallest + HEAD, btn)
    z["roof_out"] = z["roof_in"] + ROOF
    z["split"] = t + b.get("split", 4.0)
    return z


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def rbox(x, y, sx, sy, r, z0, z1):
    """Upright block centred on x, y with rounded corners."""
    return cq.Workplane("XY", origin=(x, y, z0)).rect(sx, sy).extrude(z1 - z0).edges("|Z").fillet(r)


def shell(b, grow, z0, z1):
    """Inner outline of the case, grown by `grow`."""
    x0, y0, x1, y1 = b["cav"]
    r = b["board"]["r"] + GAP + grow if grow else CAV_R
    return rbox((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 + 2 * grow, y1 - y0 + 2 * grow,
                r, z0, z1)


def opening(b, o):
    """Cutter for a hole in one side wall. A closed one stops short of the outer face."""
    cx0, cy0, cx1, cy1 = b["cav"]
    out = WALL - KNOCK if o.get("closed") else WALL + 1
    a, h, ins = o["pos"], o["width"] / 2, 0.3
    x0, y0, x1, y1 = {
        "left": (cx0 - out, a - h, cx0 + ins, a + h), "right": (cx1 - ins, a - h, cx1 + out, a + h),
        "bottom": (a - h, cy0 - out, a + h, cy0 + ins), "top": (a - h, cy1 - ins, a + h, cy1 + out)}[o["edge"]]
    return box(x0, y0, o["z0"], x1, y1, o["z1"])


def slots(v, z0, z1):
    """Cooling slots across a rectangle of the lid or the floor, no support needed."""
    x0, y0, x1, y1 = v["x0"], v["y0"], v["x1"], v["y1"]
    n = int((y1 - y0 + VENT_GAP) // (VENT_W + VENT_GAP))
    start = (y0 + y1 - n * VENT_W - (n - 1) * VENT_GAP) / 2 + VENT_W / 2
    cut = cq.Workplane("XY")
    for i in range(n):
        y = start + i * (VENT_W + VENT_GAP)
        cut = cut.union(rbox((x0 + x1) / 2, y, x1 - x0, VENT_W, VENT_W / 2 - 0.01, z0, z1))
    return cut


def side_slots(b, v, z):
    """Upright cooling slots through a long side wall of the lid."""
    cx0, _, cx1, _ = b["cav"]
    x0, x1 = (cx1 - 0.3, cx1 + WALL + 1) if v["in"] == "right" else (cx0 - WALL - 1, cx0 + 0.3)
    n = int((v["y1"] - v["y0"] + VENT_GAP) // (VENT_W + VENT_GAP))
    start = (v["y0"] + v["y1"] - n * VENT_W - (n - 1) * VENT_GAP) / 2
    cut = cq.Workplane("XY")
    for i in range(n):
        y = start + i * (VENT_W + VENT_GAP)
        cut = cut.union(box(x0, y, z["split"] + LIP_H + 2, x1, y + VENT_W, z["roof_in"] - 1.5))
    return cut


def catch(b, z, grow, r, length):
    """Round ridge along the wall at the module end (top edge of the board)."""
    x0, _, x1, y1 = b["cav"]
    y = y1 + grow
    return (cq.Workplane("YZ", origin=((x0 + x1 - length) / 2, y, z["split"] + 1.1)).circle(r).extrude(length))


def make_base(b, z):
    fo, fi, sp = z["floor_out"], z["floor_in"], z["split"]
    body = shell(b, WALL, fo, sp).faces("<Z").edges().chamfer(0.8)
    body = body.cut(shell(b, 0, fi, sp + 1))
    tongue = shell(b, LIP_T, sp - 1, sp + LIP_H).cut(shell(b, 0, sp - 2, sp + LIP_H + 1))
    ridge = catch(b, z, LIP_T, SNAP, b.get("catch", 12.0)).cut(shell(b, 0, sp - 2, sp + 9))
    body = body.union(tongue).union(ridge)
    for h in b["holes"]:
        x, y = h["x"], h["y"]
        body = body.union(cyl(x, y, FOOT_D, fo + 0.8, -(b["under_max"] + 0.3))).union(cyl(x, y, POST_D, fo + 0.8, 0))
        if h.get("peg"):
            body = body.union(cyl(x, y, PEG_D, -1, b["t"] + 1.2).faces(">Z").chamfer(0.3))
    body = body.intersect(shell(b, WALL, fo - 1, sp + 9))
    for h in b["holes"]:
        if h.get("peg"):
            continue
        x, y, zt, s = h["x"], h["y"], fo + HEAD_H, SCREW_D / 2
        body = body.cut(cyl(x, y, SCREW_D, fo - 1, 1)).cut(cyl(x, y, HEAD_D, fo - 1, zt))
        # two stepped layers, so the roof of the recess prints as short bridges
        body = body.cut(cyl(x, y, HEAD_D, zt, zt + 0.2).intersect(box(x - 9, y - s, zt, x + 9, y + s, zt + 0.2)))
        body = body.cut(box(x - s, y - s, zt, x + s, y + s, zt + 0.4))
    for o in b["openings"]:
        body = body.cut(opening(b, o))
    for v in b.get("vents", []):
        if v["in"] == "base":
            body = body.cut(slots(v, fo - 1, fi + 0.5))
    return body


def make_lid(b, z):
    t, sp, ri, ro = b["t"], z["split"], z["roof_in"], z["roof_out"]
    cx0, _, cx1, _ = b["cav"]
    body = shell(b, WALL, sp, ro).faces(">Z").edges().chamfer(1.0)
    body = body.cut(shell(b, 0, sp - 1, ri))
    body = body.cut(shell(b, LIP_T + FIT, sp - 1, sp + LIP_H + FIT))
    body = body.cut(catch(b, z, LIP_T, SNAP + 0.15, b.get("catch", 12.0) + 1))
    for h in b["holes"]:
        if h.get("no_lid_post"):      # keeps the way free for the USB plug
            continue
        x, y = h["x"], h["y"]
        body = body.union(cyl(x, y, POST_D, t, ri + 0.5))
        wall = cx0 - 0.5 if x - cx0 < cx1 - x else cx1 + 0.5
        body = body.union(box(min(x, wall), y - RIB / 2, sp + LIP_H + FIT + 0.4, max(x, wall), y + RIB / 2, ri + 0.5))
    for s in b["switches"]:
        zg = t + s["top"] + REST + FL_T + PLAY
        x, y, w, h, _, g = cap_size(b, s)
        guide = rbox(x, y, w + 2 * (BTN_FIT + g), h + 2 * (BTN_FIT + g), BTN_R + BTN_FIT + g, zg, ri + 0.5)
        body = body.union(guide.intersect(shell(b, 0.5, zg - 1, ro)))
    for l in b.get("leds", []):      # optional tube that leads the light up to its window
        if "tube" in l:
            tube = box(l["x"] - l["w"] / 2 - TUBE_T, l["y"] - l["h"] / 2 - TUBE_T, t + l["tube"],
                       l["x"] + l["w"] / 2 + TUBE_T, l["y"] + l["h"] / 2 + TUBE_T, ri + 0.5)
            body = body.union(tube)
    for s in b["switches"]:
        x, y, w, h, _, _ = cap_size(b, s)
        body = body.cut(rbox(x, y, w + 2 * BTN_FIT, h + 2 * BTN_FIT, BTN_R + BTN_FIT, t + s["top"], ro + 1))
    for h in b["holes"]:
        d, top = (PEG_D + 0.4, t + 1.6) if h.get("peg") else (PILOT_D, t + PILOT_L)
        body = body.cut(cyl(h["x"], h["y"], d, t - 1, top))
    for o in b["openings"]:
        body = body.cut(opening(b, o))
    for l in b.get("leds", []):      # window with a thin skin, printed flat on the bed
        r = min(l["w"], l["h"]) / 2 - 0.01
        low = t + l["tube"] - 1 if "tube" in l else ri - 0.5
        body = body.cut(rbox(l["x"], l["y"], l["w"], l["h"], r, low, ro - SKIN))
    for p in b.get("pinholes", []):
        body = body.cut(cyl(p["x"], p["y"], p.get("d", 2), ri - 1, ro + 1))
    for v in b.get("vents", []):
        if v["in"] == "lid":
            body = body.cut(slots(v, ri - 0.5, ro + 1))
        elif v["in"] in ("left", "right"):
            body = body.cut(side_slots(b, v, z))
    return body


def icon(name, x, y, z0):
    if name == "stop":
        return box(x - 2, y - 2, z0, x + 2, y + 2, z0 + 2)
    k = 1 if name == "up" else -1
    pts = [(x - 2.7, y - 1.9 * k), (x + 2.7, y - 1.9 * k), (x, y + 2.3 * k)]
    return cq.Workplane("XY", origin=(0, 0, z0)).polyline(pts).close().extrude(2)


def make_button(b, z, s):
    z0, top = b["t"] + s["top"] + REST, z["roof_out"] + PROUD
    x, y, w, h, fx, _ = cap_size(b, s)
    cap = rbox(x, y, w, h, BTN_R, z0, top).faces(">Z").edges().chamfer(0.6)
    flange = rbox(x, y, w + 2 * fx, h + 2 * FL_Y, BTN_R + FL_Y, z0, z0 + FL_T)
    return cap.union(flange).cut(icon(s["name"], x, y, top - 0.6))


def make_board(b):
    """Simple stand-in for the populated board, for checks and pictures."""
    t, w, d, r = b["t"], b["board"]["w"], b["board"]["d"], b["board"]["r"]
    pcb = rbox(w / 2, d / 2, w, d, r, 0, t)
    for c in b.get("cutouts", []):
        pcb = pcb.cut(box(c["x0"] - (c["x0"] == 0), c["y0"], -1, c["x1"], c["y1"], t + 1))
    for h in b["holes"]:
        pcb = pcb.cut(cyl(h["x"], h["y"], h["d"], -1, t + 1))
    parts = {p["name"]: box(p["x0"], p["y0"], t + p.get("z", 0), p["x1"], p["y1"], t + p["h"]) for p in b["parts"]}
    for s in b["switches"]:
        parts["plunger_" + s["name"]] = cyl(s["x"], s["y"], 3.5, t + 3.5, t + s["top"])
    return pcb, parts


def build(b):
    z = levels(b)
    parts = {"base": make_base(b, z), "lid": make_lid(b, z)}
    for s in b["switches"]:
        parts["button_" + s["name"]] = make_button(b, z, s)
    return z, parts


def print_pose(name, wp):
    """Turn a part the way it goes on the print bed, resting on Z = 0."""
    if name == "lid":
        wp = wp.rotate((0, 0, 0), (1, 0, 0), 180)
    bb = wp.val().BoundingBox()
    return wp.translate((-bb.center.x, -bb.center.y, -bb.zmin))


def main():
    here = Path(__file__).resolve().parent
    b = load(sys.argv[1] if len(sys.argv) > 1 else here / "board.json")
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else here
    z, parts = build(b)
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "step").mkdir(parents=True, exist_ok=True)
    asm = cq.Assembly(name="gate_remote_case")
    for n, wp in parts.items():
        p = print_pose(n, wp)
        cq.exporters.export(p, str(out / "stl" / f"{n}.stl"), tolerance=0.02, angularTolerance=0.15)
        cq.exporters.export(p, str(out / "step" / f"{n}.step"))
        asm.add(wp, name=n)
    asm.export(str(out / "step" / "case_assembled.step"))
    x0, y0, x1, y1 = b["cav"]
    print("levels", {k: round(v, 2) for k, v in z.items()})
    print("case outside", round(x1 - x0 + 2 * WALL, 1), "x", round(y1 - y0 + 2 * WALL, 1), "x",
          round(z["roof_out"] - z["floor_out"], 1), "mm, buttons stand", PROUD, "mm above that")


if __name__ == "__main__":
    main()
