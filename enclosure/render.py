"""Pictures of the case, drawn off screen with VTK."""
import sys
from pathlib import Path

import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import numpy as np
import cadquery as cq

import enclosure as e

here = Path(__file__).resolve().parent
b = e.load(sys.argv[1] if len(sys.argv) > 1 else here / "board.json")
out = Path(sys.argv[2]) if len(sys.argv) > 2 else here
(out / "images").mkdir(parents=True, exist_ok=True)
z, parts = e.build(b)
pcb, comps = e.make_board(b)
model = Path(sys.argv[3]) if len(sys.argv) > 3 else here / "../pcb/docs/gate-remote.step"
if model.exists():      # draw the PCB's own 3D model instead of plain blocks
    comps = {}
    for i, s in enumerate(cq.importers.importStep(str(model)).translate((0, b["board"]["d"], 0)).solids().vals()):
        bb, name = s.BoundingBox(), "part"
        if bb.ylen > 0.9 * b["board"]["d"]:
            pcb = cq.Workplane(s)
            continue
        for q in b["parts"]:
            if q["x0"] - 1 < bb.center.x < q["x1"] + 1 and q["y0"] - 1 < bb.center.y < q["y1"] + 1:
                name = q["name"]
        comps[f"{name}_{i}"] = cq.Workplane(s)
COL = {"base": (.30, .34, .40), "lid": (.70, .73, .77), "button_up": (.20, .62, .38), "button_stop": (.84, .24, .22),
       "button_down": (.18, .45, .78), "pcb": (.08, .36, .22)}


def actor(wp, color, dz=0.0, opacity=1.0):
    vs, ts = wp.val().tessellate(0.05, 0.2) if len(wp.vals()) == 1 else wp.combine().val().tessellate(0.05, 0.2)
    pts = np.array([v.toTuple() for v in vs]) + (0, 0, dz)
    tri = np.hstack([np.full((len(ts), 1), 3), np.array(ts)]).astype(np.int64)
    pd, vp, ca = vtk.vtkPolyData(), vtk.vtkPoints(), vtk.vtkCellArray()
    vp.SetData(numpy_to_vtk(pts, deep=True))
    ca.ImportLegacyFormat(numpy_to_vtkIdTypeArray(tri.ravel(), deep=True))
    pd.SetPoints(vp); pd.SetPolys(ca)
    cl = vtk.vtkCleanPolyData(); cl.SetInputData(pd); cl.SetAbsoluteTolerance(1e-4); cl.ToleranceIsAbsoluteOn(); cl.Update(); pd = cl.GetOutput()
    nf = vtk.vtkPolyDataNormals(); nf.SetInputData(pd); nf.SplittingOn(); nf.SetFeatureAngle(25)
    mp = vtk.vtkPolyDataMapper(); mp.SetInputConnection(nf.GetOutputPort()); mp.ScalarVisibilityOff(); mp.SetResolveCoincidentTopologyToPolygonOffset()
    a = vtk.vtkActor(); a.SetMapper(mp)
    p = a.GetProperty(); p.SetColor(*color); p.SetOpacity(opacity); p.SetAmbient(.25); p.SetDiffuse(.75); p.SetSpecular(.12)
    ed = vtk.vtkFeatureEdges(); ed.SetInputData(pd); ed.BoundaryEdgesOff(); ed.NonManifoldEdgesOff(); ed.SetFeatureAngle(30)
    em = vtk.vtkPolyDataMapper(); em.SetInputConnection(ed.GetOutputPort()); em.ScalarVisibilityOff()
    ea = vtk.vtkActor(); ea.SetMapper(em); ea.GetProperty().SetColor(.12, .13, .15); ea.GetProperty().SetLineWidth(1.4)
    return [a, ea]


def shot(name, items, direction, size=(1500, 1100), zoom=1.0):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for it in items:
        for a in actor(*it):
            ren.AddActor(a)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.SetMultiSamples(8); win.SetSize(*size); win.AddRenderer(ren)
    cam = ren.GetActiveCamera(); cam.SetFocalPoint(0, 0, 0); cam.SetPosition(*direction)
    cam.SetViewUp(0, 1, 0) if abs(direction[2]) > 5 * max(abs(direction[0]), abs(direction[1])) else cam.SetViewUp(0, 0, 1)
    cam.ParallelProjectionOn(); ren.ResetCamera(); cam.Zoom(1.25 * zoom); ren.ResetCameraClippingRange()
    win.Render()
    w = vtk.vtkWindowToImageFilter(); w.SetInput(win); w.ReadFrontBufferOff(); w.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(str(out / "images" / f"{name}.png")); wr.SetInputConnection(w.GetOutputPort()); wr.Write()


def comp_color(n):
    if n.startswith("plunger"): return (.15, .15, .15)
    if "lm2596" in n: return (.20, .34, .62)
    if "capacitor" in n: return (.12, .30, .48)
    if "terminal" in n or n.startswith("J"): return (.16, .52, .32)
    if "relay" in n or n.startswith("K"): return (.10, .22, .72)
    if n.startswith("part"): return (.75, .72, .6)
    return (.35, .37, .4)


case = [(wp, COL.get(n, (.6, .6, .6)), 0) for n, wp in parts.items()]
board = [(pcb, COL["pcb"], 0)] + [(wp, comp_color(n), 0) for n, wp in comps.items()]
shot("assembled", case + board, (0.8, -1, 0.95))
shot("assembled_back", case + board, (-0.75, 1, 0.8))
shot("top", case, (0, 0, 1), size=(1000, 1500))
H = z["roof_out"] - z["floor_out"]
ex = [(parts["base"], COL["base"], -1.3 * H)] + [(w, c, 0) for w, c, _ in board]
ex += [(wp, COL[n], 1.5 * H) for n, wp in parts.items() if n.startswith("button")]
ex += [(parts["lid"], COL["lid"], 3.0 * H)]
shot("exploded", ex, (-0.75, -1, 0.7), size=(1300, 1700))
xc = b["switches"][0]["x"]
keep = e.box(-50, -50, -50, xc, 300, 100)
cut = [(wp.intersect(keep), COL[n], 0) for n, wp in parts.items()]
cut += [(pcb.intersect(keep), COL["pcb"], 0)]
for n, wp in comps.items():
    k = wp.intersect(keep)
    if k.solids().size():
        cut.append((k, comp_color(n), 0))
shot("section_buttons", cut, (1, -0.0001, 0.0001), size=(1900, 700))
