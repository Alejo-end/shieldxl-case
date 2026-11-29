# Finds thin places in the print files: walls, fins and bridges under two extrusion lines.
# It reads the parts from OUT/shieldXL_snug_case.FCStd, in the frame of the case, fills each
# with voxels of 0.15 mm, takes away every place that a ball of THIN mm fits into, and lists
# what is left and stands away from the thick body. The edges and corners of a thick body
# are not listed.
#
# Run:   OUT=square-keys /Applications/FreeCAD.app/Contents/Resources/bin/freecadcmd thin_check.py
# It writes OUT/thin_report.json. THIN=0.8 sets the limit, PARTS=Tray,Slider picks parts.
import os, sys, json, math
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw
import FreeCAD as App, Part

HERE = os.environ.get("SNUGDIR", os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd())
OUT = os.path.join(HERE, os.environ.get("OUT", "square-keys"))
THIN = float(os.environ.get("THIN", 0.8))
RES = float(os.environ.get("RES", 0.15))
MINVOL = float(os.environ.get("MINVOL", 0.15))      # mm3: smaller places are not listed
PARTS = os.environ.get("PARTS", "Tray,Cover,Travel_lid,Slider,Display_rest").split(",")
V = App.Vector


def voxels(mesh):
    bb = mesh.BoundBox
    x0, y0, z0 = bb.XMin - 1, bb.YMin - 1, bb.ZMin - 1
    w, h = int((bb.XLength + 2) / RES) + 1, int((bb.YLength + 2) / RES) + 1
    nz = int((bb.ZLength + 2) / RES) + 1
    vox = np.zeros((nz, h, w), bool)
    for k in range(nz):
        for wire in mesh.slice(V(0, 0, 1), z0 + (k + 0.5) * RES + 1e-4):
            lp = wire.discretize(Deflection=0.01)
            if len(lp) < 3: continue
            im = Image.new("1", (w, h), 0)
            ImageDraw.Draw(im).polygon([((q.x - x0) / RES, (q.y - y0) / RES) for q in lp], fill=1)
            vox[k] ^= np.array(im, bool)
    return vox, (x0, y0, z0)


def thin_places(mesh, name):
    vox, org = voxels(mesh)
    r = THIN / 2 - RES / 2                           # a wall of exactly THIN must pass
    d_out = ndimage.distance_transform_edt(vox, sampling=RES)
    core = d_out > r                                 # centres of balls that fit
    d_core = ndimage.distance_transform_edt(~core, sampling=RES)
    thin = vox & (d_core > r * 1.75 + RES)           # an edge of a thick body is within r * sqrt(3) of the core
    lab, cnt = ndimage.label(thin, np.ones((3, 3, 3)))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        m = lab[sl] == i + 1
        vol = float(m.sum()) * RES ** 3
        if vol < MINVOL: continue
        grow = tuple(slice(max(s.start - 4, 0), s.stop + 4) for s in sl)
        t = 2 * float(d_out[grow][ndimage.binary_dilation(lab[grow] == i + 1, iterations=3) & vox[grow]].max())
        o = {"part": name, "volume_mm3": round(vol, 2), "thickness_about_mm": round(min(t, THIN), 2)}
        for a, s, c0 in (("z", sl[0], org[2]), ("y", sl[1], org[1]), ("x", sl[2], org[0])):
            o[a] = [round(c0 + s.start * RES, 1), round(c0 + s.stop * RES, 1)]
        out.append(o)
    return sorted(out, key=lambda o: -o["volume_mm3"])


res = {"limit_mm": THIN, "voxel_mm": RES, "parts": {}}
doc = App.openDocument(os.path.join(OUT, "shieldXL_snug_case.FCStd"))
for part in PARTS:
    obj = doc.getObject(part)
    if obj is None: continue
    places = thin_places(obj.Shape, part)
    res["parts"][part] = places
    print("THIN", part, len(places))
    for g in places[:40]: print("   ", json.dumps(g))
json.dump(res, open(os.path.join(OUT, "thin_report.json"), "w"), indent=1)
