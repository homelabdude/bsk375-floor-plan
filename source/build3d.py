"""Turn model.json into a list of boxes for the 3D viewer and the drawings.
Box = [x0, x1, y0, y1, z0, z1, material, floor]  in building feet (x across, y front->back, z up).
"""
import json
import numpy as np

m = json.load(open("model.json"))
BW, BD = m["building"]
SB = m["setback"]
G = 0.125                      # grid step (1.5")
NX, NY = round(BW / G), round(BD / G)
SLAB = 0.5
LV = {"GF": 1.5, "FF": 12.0, "SF": 22.0, "RF": 32.0, "MT": 41.0}
CEIL = {"GF": 11.5, "FF": 21.5, "SF": 31.5, "RF": 41.0}
DOOR_H = 7.0

boxes = []
def B(x0, x1, y0, y1, z0, z1, mat, fl):
    boxes.append([round(x0, 4), round(x1, 4), round(y0, 4), round(y1, 4), round(z0, 4), round(z1, 4), mat, fl])

def mask(rects):
    a = np.zeros((NX, NY), bool)
    for r in rects:
        x0, y0, x1, y1 = r
        a[round(x0 / G):round(x1 / G), round(y0 / G):round(y1 / G)] = True
    return a

def greedy(a):
    a = a.copy(); out = []
    for i in range(NX):
        j = 0
        while j < NY:
            if not a[i, j]:
                j += 1; continue
            j1 = j
            while j1 < NY and a[i, j1]: j1 += 1
            i1 = i + 1
            while i1 < NX and a[i1, j:j1].all(): i1 += 1
            a[i:i1, j:j1] = False
            out.append((i * G, i1 * G, j * G, j1 * G))
            j = j1
    return out

# ---------- openings: type per door, plus windows ----------
GLASS_DOORS = {("FF", (3.0, 4.5, 6.0, 5.25)), ("FF", (12.5, 4.5, 19.0, 5.25)), ("SF", (19.0, 7.5, 24.0, 8.25)),
               ("SF", (2.5, 7.5, 13.0, 8.25))}
# main sliding doors onto the balcony / terrace: wooden frame, no grill
NO_GRILL = {("FF", (12.5, 4.5, 19.0, 5.25)), ("SF", (19.0, 7.5, 24.0, 8.25)), ("SF", (2.5, 7.5, 13.0, 8.25))}
WOOD_DOORS = {("GF", (21.5, 18.0, 24.5, 18.75)), ("GF", (8.0, 18.0, 10.75, 18.75)), ("RF", (19.0, 22.125, 24.0, 22.5))}
# windows: rect in plan through the wall, sill, head
WIN = {
 "GF": [((0, 28, 0.75, 32), 3, 7), ((3, 35.75, 7, 36.5), 3, 7), ((0, 20.5, 0.75, 23.5), 3.5, 7),
        ((14.5, 35.75, 16.5, 36.5), 5.5, 7), ((25.25, 27, 26, 33), 4, 8)],
 "FF": [((0, 26.5, 0.75, 31), 3, 7), ((2.5, 35.75, 7, 36.5), 3, 7), ((0, 16, 0.75, 21), 3, 7),
        ((0, 7, 0.75, 11.5), 3.5, 7), ((6.5, 4.5, 10.5, 5.25), 3, 7.5), ((14.5, 35.75, 16.5, 36.5), 5.5, 7),
        ((25.25, 27, 26, 33), 4, 8)],
 "SF": [((0, 11, 0.75, 16), 3, 7), ((25.25, 11, 26, 17), 3, 7),          # theatre (back-left) has no windows
        ((14.5, 35.75, 16.5, 36.5), 5.5, 7), ((25.25, 27, 26, 33), 4, 8)],
 "RF": [((25.25, 27, 26, 33), 4, 7)],
}

FR, FD = 0.25, 0.3              # wooden frame: member face 3", depth 3.6"
BAR, BAR_GAP = 0.06, 0.375      # grill: 3/4" square bars at 4.5" centres
PANE = 2.5                      # add a mullion roughly every 2'-6"

def glazed(x0, y0, x1, y1, za, zb, fl, mid_rail=True, grill=True):
    """Glass in a wooden frame with mullions, plus a metal grill near the outside face.
    Works in opening coords: u runs along the wall, v runs through it."""
    along_y = (x1 - x0) < (y1 - y0)
    u0, u1, v0, v1 = (y0, y1, x0, x1) if along_y else (x0, x1, y0, y1)
    outside_low = ((x0 + x1) / 2 < BW / 2) if along_y else ((y0 + y1) / 2 < BD / 2)
    c = (v0 + v1) / 2
    def P(a0, a1, b0, b1, zl, zh, mat):
        if along_y: B(b0, b1, a0, a1, zl, zh, mat, fl)
        else:       B(a0, a1, b0, b1, zl, zh, mat, fl)
    P(u0, u1, c - 0.03, c + 0.03, za, zb, "glass")
    # frame: jambs, sill, head, mullions (and a transom on windows taller than 3')
    P(u0, u0 + FR, c - FD / 2, c + FD / 2, za, zb, "wood")
    P(u1 - FR, u1, c - FD / 2, c + FD / 2, za, zb, "wood")
    P(u0, u1, c - FD / 2, c + FD / 2, za, za + FR, "wood")
    P(u0, u1, c - FD / 2, c + FD / 2, zb - FR, zb, "wood")
    n = max(1, round((u1 - u0) / PANE))
    for i in range(1, n):
        um = u0 + (u1 - u0) * i / n
        P(um - FR / 2, um + FR / 2, c - FD / 2, c + FD / 2, za, zb, "wood")
    if mid_rail and zb - za > 3.0:
        zt = zb - (zb - za) / 3
        P(u0, u1, c - FD / 2, c + FD / 2, zt - FR / 2, zt + FR / 2, "wood")
    if not grill:
        return
    # grill: sits inside the reveal, just behind the outside face of the wall
    vo = (v0 + 0.12) if outside_low else (v1 - 0.12 - BAR)
    g0, g1, h0, h1 = u0, u1, za, zb            # bars run into the reveal on all four sides
    k = max(1, round((g1 - g0) / BAR_GAP))
    for i in range(1, k):
        ub = g0 + (g1 - g0) * i / k
        P(ub - BAR / 2, ub + BAR / 2, vo, vo + BAR, h0, h1, "grill")
    rows = max(2, round((h1 - h0) / 2.0) + 1)
    for j in range(rows):
        zr = h0 + (h1 - h0 - BAR) * j / (rows - 1)
        P(g0, g1, vo, vo + BAR, zr, zr + BAR * 1.5, "grill")

for fl in ["GF", "FF", "SF", "RF"]:
    f = m["floors"][fl]
    z0, z1 = LV[fl], CEIL[fl]
    enc = mask(f["enclosed"])
    rooms = mask([r["rect"] for r in f["rooms"]])
    wall = enc & ~rooms
    doors = mask([d for d in f["doors"]]) & wall
    wins = WIN.get(fl, [])
    winm = mask([w[0] for w in wins]) & wall & ~doors
    solid = wall & ~doors & ~winm
    for (x0, x1, y0, y1) in greedy(solid):
        B(x0, x1, y0, y1, z0, z1, "wall", fl)
    for d in f["doors"]:
        x0, y0, x1, y1 = d
        B(x0, x1, y0, y1, z0 + DOOR_H, z1, "wall", fl)        # lintel
        thin_x = (x1 - x0) < (y1 - y0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        key = (fl, tuple(d))
        if key in GLASS_DOORS:
            glazed(x0, y0, x1, y1, z0, z0 + DOOR_H, fl, mid_rail=False, grill=key not in NO_GRILL)
        elif key in WOOD_DOORS:
            B(x0, x1, cy - 0.08, cy + 0.08, z0, z0 + DOOR_H, "timber", fl)
    for (r, sill, head) in wins:
        x0, y0, x1, y1 = r
        B(x0, x1, y0, y1, z0, z0 + sill, "wall", fl)
        B(x0, x1, y0, y1, z0 + head, z1, "wall", fl)
        glazed(x0, y0, x1, y1, z0 + sill, z0 + head, fl)

# ---------- slabs ----------
HOLES = [(18.5, 25.75, 25.25, 35.75), (13.125, 22.5, 18.125, 27.5)]
full = mask([(0, 0, BW, BD)])
for fl, lv in (("FF", LV["FF"]), ("SF", LV["SF"]), ("RF", LV["RF"])):
    for (x0, x1, y0, y1) in greedy(full & ~mask(HOLES)):
        B(x0, x1, y0, y1, lv - SLAB, lv, "slab", fl)
B(0, BW, 18.0, BD, 0, LV["GF"], "plinth", "GF")
B(0, BW, 0, 18.0, 0, 0.5, "paving", "GF")
for (x0, x1, y0, y1) in greedy(mask(m["floors"]["RF"]["enclosed"])):
    B(x0, x1, y0, y1, LV["MT"], LV["MT"] + SLAB, "slab", "RF")
# timber soffits under the balcony and terrace (as in the render)
B(0.75, 25.25, 0.25, 4.5, LV["SF"] - SLAB - 0.08, LV["SF"] - SLAB, "timber", "FF")
B(0.75, 25.25, 0.25, 7.5, LV["RF"] - SLAB - 0.08, LV["RF"] - SLAB, "timber", "SF")

# ---------- stair (18 risers per floor, 10" treads) ----------
T = 10 / 12
for fl, nxt in (("GF", "FF"), ("FF", "SF"), ("SF", "RF")):
    z0 = LV[fl]; r = (LV[nxt] - z0) / 18
    for i in range(1, 9):
        y = 25.75 + (i - 1) * T
        B(18.5, 21.875, y, y + T, z0 + i * r - 0.6, z0 + i * r, "stair", fl)
    B(18.5, 25.25, 25.75 + 8 * T, 35.75, z0 + 9 * r - SLAB, z0 + 9 * r, "stair", fl)
    for j in range(1, 9):
        y = 25.75 + 8 * T - j * T
        B(21.875, 25.25, y, y + T, z0 + (9 + j) * r - 0.6, z0 + (9 + j) * r, "stair", fl)
    B(21.8, 21.95, 25.75, 25.75 + 8 * T, z0, LV[nxt] - SLAB, "wall", fl)   # central spine wall

# ---------- columns, railings, parapet ----------
for cx in (0, BW - 0.75):
    B(cx, cx + 0.75, 0, 0.75, 0.5, LV["FF"] - SLAB, "wall", "GF")
for fl, depth in (("FF", 4.5), ("SF", 7.5)):
    z = LV[fl]
    B(0, BW, 0, 0.1, z, z + 3.5, "rail", fl)
    B(0, BW, -0.02, 0.12, z + 3.5, z + 3.6, "frame", fl)
    for (x0, x1) in ((0, 0.4), (BW - 0.4, BW)):
        B(x0, x1, 0, depth, z, z + 3.5, "wall", fl)        # side upstands
    # planters, as in the render
    B(0.8, 6.5, 0.2, 1.6, z, z + 1.6, "planter", fl)
    B(BW - 4.5, BW - 0.8, 0.2, 1.6, z, z + 1.4, "planter", fl)
z = LV["RF"]
B(0, BW, 0, 0.1, z, z + 3.5, "rail", "RF")
B(0, BW, -0.02, 0.12, z + 3.5, z + 3.6, "frame", "RF")
B(0, 0.375, 0, BD, z, z + 3.5, "wall", "RF"); B(BW - 0.375, BW, 0, 22.125, z, z + 3.5, "wall", "RF")
B(0.375, 18.125, BD - 0.375, BD, z, z + 3.5, "wall", "RF")
for (x0, x1, y0, y1, h) in ((0.8, 8.5, 0.2, 1.8, 1.8), (10, 15, 0.2, 1.8, 1.6), (16.5, 25.2, 0.2, 1.8, 1.8)):
    B(x0, x1, y0, y1, z, z + h, "planter", "RF")
# roof pergola: steel frame + timber slats running front-back
PZ = 40.5
for (px, py) in ((0.4, 0.4), (BW - 0.8, 0.4), (0.4, 16.0), (BW - 0.8, 16.0)):
    B(px, px + 0.4, py, py + 0.4, z, PZ, "frame", "RF")
B(0.4, BW - 0.4, 0.4, 0.8, PZ - 0.6, PZ, "frame", "RF"); B(0.4, BW - 0.4, 16.0, 16.4, PZ - 0.6, PZ, "frame", "RF")
xx = 1.0
while xx < BW - 1.0:
    B(xx, xx + 0.25, 0.4, 16.4, PZ, PZ + 0.45, "timber", "RF"); xx += 0.9
# facade finishes read off the render
B(20.25, 25.25, 4.38, 4.5, LV["FF"], LV["SF"] - SLAB, "slats", "FF")       # FF right: timber slats (pooja front wall)
B(BW, BW + 0.25, 0, 4.5, LV["FF"] - SLAB, LV["RF"] - SLAB, "slats", "FF")  # tall timber fin on the right edge

# ---------- site: compound wall, gate, cars ----------
L, Rr, F, Bk = -SB["left"], BW + SB["right"], -SB["front"], BD + SB["rear"]
B(L, L + 0.5, F, Bk, 0, 5, "cwall", "SITE"); B(Rr - 0.5, Rr, F, Bk, 0, 5, "cwall", "SITE")
B(L, Rr, Bk - 0.5, Bk, 0, 5, "cwall", "SITE")
B(L, L + 1.2, F, F + 1.2, 0, 5.5, "cwall", "SITE"); B(Rr - 1.2, Rr, F, F + 1.2, 0, 5.5, "cwall", "SITE")
gx = L + 1.3
while gx < Rr - 1.3:
    B(gx, gx + 0.12, F + 0.5, F + 0.62, 0.3, 5.2, "gate", "SITE"); gx += 0.42
B(L + 1.2, Rr - 1.2, F + 0.45, F + 0.67, 0.2, 0.4, "gate", "SITE")
B(L + 1.2, Rr - 1.2, F + 0.45, F + 0.67, 5.1, 5.3, "gate", "SITE")
cw, cl = m["suv_ft"]
for cx in (2.75, 2.75 + cw + 3.0):
    B(cx, cx + cw, 0.5, 0.5 + cl, 1.0, 3.6, "car", "GF")
    B(cx + 0.3, cx + cw - 0.3, 3.5, 0.5 + cl - 1.5, 3.6, 6.1, "car", "GF")

# ---------- furniture and fittings (see furniture.py) ----------
from furniture import furnish
furnish(B, LV)

# expand slat panels into strips with a dark backing
out = []
for b in boxes:
    if b[6] != "slats":
        out.append(b); continue
    x0, x1, y0, y1, z0, z1, _, fl = b
    out.append([x0, x1, y0, y1, z0, z1, "backing", fl]) if (x1 - x0) > (y1 - y0) else out.append([x0, x1, y0, y1, z0, z1, "backing", fl])
    if (x1 - x0) >= (y1 - y0):
        t = x0 + 0.1
        while t + 0.22 <= x1:
            out.append([round(t, 3), round(t + 0.22, 3), y0 - 0.12, y1, z0, z1, "timber", fl]); t += 0.4
    else:
        t = y0 + 0.1
        while t + 0.22 <= y1:
            out.append([x0, x1 + 0.12, round(t, 3), round(t + 0.22, 3), z0, z1, "timber", fl]); t += 0.4
boxes = out

# rooms for labels / measuring targets
labels = []
for fl in ["GF", "FF", "SF", "RF"]:
    for r in m["floors"][fl]["rooms"]:
        if r["name"] and r["name"] not in ("Landing",):
            x0, y0, x1, y1 = r["rect"]
            labels.append(dict(fl=fl, name=r["name"], x=(x0 + x1) / 2, y=(y0 + y1) / 2, z=LV[fl],
                               w=x1 - x0, d=y1 - y0, dims=r.get("dims")))

scene = dict(building=[BW, BD], setback=SB, plot=m["plot"], levels=LV, boxes=boxes, labels=labels)
json.dump(scene, open("scene.json", "w"), separators=(",", ":"))
print(len(boxes), "boxes")
