"""Turn model.json into a list of boxes for the 3D viewer.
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
UTIL_X1 = 10.5                  # FF utility / wash area runs from the left wall to here
GLASS_DOORS = {("FF", (12.5, 4.5, 19.0, 5.25)), ("SF", (22.0, 7.5, 24.75, 8.25)),
               ("SF", (2.5, 7.5, 9.5, 8.25))}
# main sliding doors onto the balcony / terrace: wooden frame, no grill
NO_GRILL = {("FF", (12.5, 4.5, 19.0, 5.25)), ("SF", (22.0, 7.5, 24.75, 8.25)), ("SF", (2.5, 7.5, 9.5, 8.25))}
# hinged and sliding door leaves (animated in the viewer). Every other door opening has no leaf:
# glass sliders are drawn in place; open arches (stair, corridor, landing) stay open.
#   (floor, opening, hinge end "lo"/"hi" along the wall, swing side "+x"/"-x"/"+y"/"-y", material, leaves)
LEAVES = [
 ("GF", (21.5, 18.0, 24.5, 18.75), "hi", "+y", "timber", 1),    # main door into the foyer
 ("GF", (8.0, 18.0, 10.75, 18.75), "lo", "+y", "timber", 1),    # staff unit entrance
 ("GF", (2.0, 25.375, 4.5, 25.75), "lo", "+y", "door", 1),      # staff bedroom
 ("GF", (12.75, 29.0, 13.125, 31.5), "hi", "+x", "door", 1),    # staff toilet (opens in)
 ("FF", (3.0, 4.5, 6.0, 5.25), "lo", "-y", "timber", 1),        # kitchen -> utility: solid door, opens out
 ("FF", (19.875, 6.5, 20.075, 9.0), "lo", "+x", "etched", 2, 6.25),   # pooja: pair of etched-glass leaves, 6'-3" tall
 ("FF", (3.0, 23.375, 6.0, 23.75), "hi", "+y", "door", 1),      # FF bedroom (hinge right, clear of the dresser stool)
 ("FF", (12.75, 28.0, 13.125, 30.5), "lo", "+x", "door", 1),    # guest corridor -> toilet (opens in)
 ("FF", (12.75, 31.125, 13.125, 33.625), "hi", "-x", "door", 1),    # bedroom -> toilet: opens OUT, so nothing inside can block it
 ("SF", (10.125, 18.625, 12.625, 19.0), "hi", "-y", "door", 1), # bedroom -> lobby
 ("SF", (9.5, 22.5, 9.875, 25.0), "lo", "-x", "door", 1),       # lobby -> theatre
 ("SF", (12.75, 29.0, 13.125, 31.5), "hi", "+x", "door", 1),    # lobby -> toilet (opens in)
 ("RF", (19.0, 22.125, 24.0, 22.5), "lo", "-y", "timber", 2),   # head room -> roof terrace, pair opening out
]
LIFT_DOOR = (14.0, 22.125, 17.0, 22.5)                           # centre-opening steel doors on GF, FF, SF
LEAF_T = 0.15
WOOD_DOORS = set()
# windows: rect in plan through the wall, sill, head
# Stair glazing: a tall window in the REAR wall behind the mid-landing. (It used to sit in the right wall,
# where the upper flight climbs straight across it.) The landing meets the glass at mid-height.
VOID = tuple(m["floors"]["FF"]["above"][0])      # double-height opening in the SF slab
VOID_WIN = (13.5, 7.5, 21.25, 8.25)       # onto the SF balcony: wooden frame, no grill
TOILET_VENT = (14.5, 35.75, 16.5, 36.5)   # small window above every shower: frosted louvres, no grill
STAIR_WIN = [((19.5, 35.75, 24.5, 36.5), 0.5, 9.75), ((19.5, 35.75, 24.5, 36.5), 0.5, 9.25)]
WIN = {
 "GF": [((0, 28, 0.75, 32), 3, 7), ((3, 35.75, 7, 36.5), 3, 7), ((0, 20.5, 0.75, 23.5), 3.5, 7),
        ((14.5, 35.75, 16.5, 36.5), 5.5, 7), STAIR_WIN[0]],
 "FF": [((0, 26.5, 0.75, 31), 3, 7), ((2.5, 35.75, 7, 36.5), 3, 7), ((0, 16, 0.75, 21), 3, 7),
        ((0, 7, 0.75, 11.5), 3.5, 7), ((6.5, 4.5, 10.5, 5.25), 3, 7.5), ((14.5, 35.75, 16.5, 36.5), 5.5, 7),
        STAIR_WIN[1]],
 "SF": [((0, 11, 0.75, 16), 3, 7), ((25.25, 11, 26, 17), 3, 7),          # theatre (back-left) has no windows
        ((14.5, 35.75, 16.5, 36.5), 5.5, 7), STAIR_WIN[1],
        (VOID_WIN, 1.0, 8.5)],                                            # tall window lighting the void
 "RF": [((25.25, 27, 26, 33), 4, 7)],
}

FR, FD = 0.25, 0.3              # wooden frame: member face 3", depth 3.6"
BAR, BAR_GAP = 0.06, 0.375      # grill: 3/4" square bars at 4.5" centres
PANE = 2.5                      # add a mullion roughly every 2'-6"

def glazed(x0, y0, x1, y1, za, zb, fl, mid_rail=True, grill=True, pane="glass", louvres=False):
    """Glass in a wooden frame with mullions, plus a metal grill near the outside face.
    Works in opening coords: u runs along the wall, v runs through it."""
    along_y = (x1 - x0) < (y1 - y0)
    u0, u1, v0, v1 = (y0, y1, x0, x1) if along_y else (x0, x1, y0, y1)
    outside_low = ((x0 + x1) / 2 < BW / 2) if along_y else ((y0 + y1) / 2 < BD / 2)
    c = (v0 + v1) / 2
    def P(a0, a1, b0, b1, zl, zh, mat):
        if along_y: B(b0, b1, a0, a1, zl, zh, mat, fl)
        else:       B(a0, a1, b0, b1, zl, zh, mat, fl)
    P(u0, u1, c - 0.03, c + 0.03, za, zb, pane)
    if louvres:                                   # frosted glass louvre ventilator: angled-blade look
        zz = za + FR + 0.2
        while zz < zb - FR - 0.1:
            P(u0 + FR, u1 - FR, c - 0.1, c + 0.1, zz, zz + 0.04, "steel"); zz += 0.3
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
        if (mask([d]) & wall).any():                           # no masonry lintel where there's no wall (pooja)
            B(x0, x1, y0, y1, z0 + DOOR_H, z1, "wall", fl)    # lintel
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
        vent = tuple(r) == TOILET_VENT
        glazed(x0, y0, x1, y1, z0 + sill, z0 + head, fl, grill=not vent and tuple(r) != VOID_WIN, pane="frosted" if vent else "glass", louvres=vent)

# ---------- slabs ----------
HOLES = [(18.5, 25.75, 25.25, 35.75), (13.125, 22.5, 18.125, 27.5)]
full = mask([(0, 0, BW, BD)])
SKYLIGHT = (13.75, 33.0, 17.5, 35.25)   # over the second-floor shower, in the roof slab (open roof above)
for fl, lv in (("FF", LV["FF"]), ("SF", LV["SF"]), ("RF", LV["RF"])):
    for (x0, x1, y0, y1) in greedy(full & ~mask(HOLES + ([SKYLIGHT] if fl == "RF" else []) + ([VOID] if fl == "SF" else []))):
        B(x0, x1, y0, y1, lv - SLAB, lv, "slab", fl)
B(0, BW, 18.0, BD, 0, LV["GF"], "plinth", "GF")
# skylight: 9" curb on the roof, a 4" ventilation gap with louvres all round, frosted glass lid that overhangs 2"
sx0, sy0, sx1, sy1 = SKYLIGHT
zr, CB = LV["RF"], 0.375
for (a0, a1, b0, b1) in ((sx0 - CB, sx1 + CB, sy0 - CB, sy0), (sx0 - CB, sx1 + CB, sy1, sy1 + CB),
                         (sx0 - CB, sx0, sy0, sy1), (sx1, sx1 + CB, sy0, sy1)):
    B(a0, a1, b0, b1, zr - SLAB, zr + 0.75, "wall", "RF")                     # curb (lines the slab opening too)
    B(a0, a1, b0, b1, zr + 0.75, zr + 0.8, "steel", "RF")
    B(a0, a1, b0, b1, zr + 1.1, zr + 1.15, "steel", "RF")
B(sx0 - CB - 0.17, sx1 + CB + 0.17, sy0 - CB - 0.17, sy1 + CB + 0.17, zr + 1.15, zr + 1.22, "frosted", "RF")
for (px, py) in ((sx0 - CB, sy0 - CB), (sx1 + CB - 0.12, sy0 - CB), (sx0 - CB, sy1 + CB - 0.12), (sx1 + CB - 0.12, sy1 + CB - 0.12)):
    B(px, px + 0.12, py, py + 0.12, zr + 0.8, zr + 1.15, "steel", "RF")      # corner posts holding the lid
B(0, BW, 0, 18.0, 0, 0.5, "paving", "GF")
for (x0, x1, y0, y1) in greedy(mask(m["floors"]["RF"]["enclosed"])):
    B(x0, x1, y0, y1, LV["MT"], LV["MT"] + SLAB, "slab", "RF")
# timber soffits under both front balconies (as in the render)
B(0.75, 25.25, 0.25, 4.5, LV["SF"] - SLAB - 0.08, LV["SF"] - SLAB, "timber", "FF")
B(0.75, 25.25, 0.25, 7.5, LV["RF"] - SLAB - 0.08, LV["RF"] - SLAB, "timber", "SF")

# double-height void: a 3'-6" glass guard on the gallery sides (same as the balcony railings), with a timber
# handrail on top and slim steel posts, so you can lean on it and look down into the living. It runs along the
# gallery and across the front of the lift passage; only the bedroom side is a wall.
vx0, vy0, vx1, vy1 = VOID
zs, GH = LV["SF"], 3.5
for (a0, a1, b0, b1) in ((vx1 - 0.06, vx1, vy0, vy1), (vx0, vx1, vy1, vy1 + 0.06)):
    along_y = (b1 - b0) > (a1 - a0)
    B(a0, a1, b0, b1, zs, zs + GH, "rail", "SF")
    if along_y: B(a0 - 0.08, a1 + 0.08, b0, b1, zs + GH, zs + GH + 0.12, "wood", "SF")
    else:       B(a0, a1, b0 - 0.08, b1 + 0.08, zs + GH, zs + GH + 0.12, "wood", "SF")
    L0, L1 = (b0, b1) if along_y else (a0, a1)
    n = max(1, round((L1 - L0) / 4.0))
    for k in range(n + 1):
        t0 = min(max(L0 + (L1 - L0) * k / n - 0.05, L0), L1 - 0.1)
        if along_y: B(a0 - 0.03, a1 + 0.03, t0, t0 + 0.1, zs, zs + GH, "frame", "SF")
        else:       B(t0, t0 + 0.1, b0 - 0.03, b1 + 0.03, zs, zs + GH, "frame", "SF")

# ---------- stair (18 risers per floor, 10" treads) ----------
# Solid stair flights with no spine wall. Each flight has its own balustrade on the inner edge: a glass panel
# following the pitch with a timber handrail 3' above the nosings, like the rail round the void. Sloped pieces
# go in SLOPES (prisms whose bottom edge runs from (y0, z0) to (y1, z1)); the viewer builds them.
SLOPES = []
def SL(x0, x1, y0, y1, z0, z1, h, mat, fl):
    SLOPES.append([round(v, 4) for v in (x0, x1, y0, y1, z0, z1, h)] + [mat, fl])
T, TREAD = 10 / 12, 0.6
RH = 3.0                               # handrail height above the nosing line
for fl, nxt in (("GF", "FF"), ("FF", "SF"), ("SF", "RF")):
    z0 = LV[fl]; r = (LV[nxt] - z0) / 18
    for i in range(1, 9):
        y = 25.75 + (i - 1) * T
        B(18.5, 21.8, y, y + T, z0 + i * r - TREAD, z0 + i * r, "stair", fl)
    B(18.5, 25.25, 25.75 + 8 * T, 35.75, z0 + 9 * r - SLAB, z0 + 9 * r, "stair", fl)   # mid-landing
    for j in range(1, 9):
        y = 25.75 + 8 * T - j * T
        B(21.95, 25.25, y, y + T, z0 + (9 + j) * r - TREAD, z0 + (9 + j) * r, "stair", fl)
    gy0, gy1 = 25.75, 25.75 + 8 * T
    # nosing lines: flight 1 climbs +y from z0+r at the first nosing; flight 2 climbs -y back to the next floor
    n1a, n1b = z0 + r, z0 + 9 * r                    # flight 1 at y = gy0, gy1
    n2a, n2b = z0 + 18 * r, z0 + 10 * r              # flight 2 at y = gy0, gy1
    for (gx, hx, za, zb) in ((21.67, 21.6, n1a, n1b), (22.02, 21.95, n2a, n2b)):
        SL(gx, gx + 0.06, gy0, gy1, za - 0.45, zb - 0.45, RH + 0.45 - 0.05, "rail", fl)   # glass, down over the tread ends
        SL(hx, hx + 0.2, gy0, gy1, za + RH - 0.05, zb + RH - 0.05, 0.15, "wood", fl)      # timber handrail
        for (py, pz) in ((gy0, za), (gy1 - 0.1, zb)):
            B(gx - 0.02, gx + 0.08, py, py + 0.1, pz - 0.45, pz + RH - 0.05, "frame", fl)   # slim end posts
# Roof: nothing climbs further, so the stair well beside the arriving flight is open. Glass guard (3'-6"),
# with a timber handrail like the void rail: across the landing edge, and along the edge of the arriving flight.
zr, GH = LV["RF"], 3.5
B(18.5, 21.95, 25.75, 25.85, zr, zr + GH, "rail", "RF")
B(18.5, 21.95, 25.67, 25.93, zr + GH, zr + GH + 0.12, "wood", "RF")
B(21.84, 21.91, 25.85, 25.75 + 8 * T, zr - SLAB, zr + GH, "rail", "RF")
B(21.775, 21.975, 25.67, 25.75 + 8 * T, zr + GH, zr + GH + 0.12, "wood", "RF")
B(21.8, 21.95, 25.75 + 8 * T - 0.1, 25.75 + 8 * T, zr - SLAB, zr + GH, "steel", "RF")   # end post

# ---------- columns, railings, parapet ----------
for cx in (0, BW - 0.75):
    B(cx, cx + 0.75, 0, 0.75, 0.5, LV["FF"] - SLAB, "wall", "GF")
for fl, depth in (("FF", 4.5), ("SF", 7.5)):
    z = LV[fl]
    rx = UTIL_X1 if fl == "FF" else 0                       # FF: glass railing only in front of the living balcony
    B(rx, BW, 0, 0.1, z, z + 3.5, "rail", fl)
    B(rx, BW, -0.02, 0.12, z + 3.5, z + 3.6, "frame", fl)
    for (x0, x1) in ((0, 0.4), (BW - 0.4, BW)):
        B(x0, x1, 0, depth, z, z + 3.5, "wall", fl)        # side upstands
    # planters, as in the render
    if fl == "FF":
        B(UTIL_X1 + 0.75, UTIL_X1 + 4.0, 0.2, 1.6, z, z + 1.6, "planter", fl)
    else:
        B(0.8, 6.5, 0.2, 1.6, z, z + 1.6, "planter", fl)
    B(BW - 4.5, BW - 0.8, 0.2, 1.6, z, z + 1.4, "planter", fl)
# FF utility / wash area: the kitchen end of the balcony, screened from the street
z, top = LV["FF"], LV["SF"] - SLAB - 0.08                   # up to the timber soffit
B(UTIL_X1, UTIL_X1 + 0.375, 0, 4.5, z, top, "wall", "FF")   # wall between utility and living balcony
B(0.4, UTIL_X1, 0, 0.375, z, z + 3.0, "wall", "FF")         # 3' parapet at the front
B(0, 0.4, 0, 4.5, z + 3.5, top, "slats", "FF")              # louvres above the side upstand
t_ = 0.55
while t_ + 0.2 <= UTIL_X1 - 0.1:                            # open vertical timber louvres: air and light, no view in
    B(t_, t_ + 0.2, 0.05, 0.3, z + 3.0, top, "timber", "FF"); t_ += 0.45
B(0.4, UTIL_X1, 0.05, 0.3, top - 0.25, top, "timber", "FF")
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
from interiors import dress
dress(B, LV, CEIL, mask, greedy)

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

def leaves():
    out = []
    for fl, (x0, y0, x1, y1), end, swing, mat, n, *hh in LEAVES:
        h = hh[0] if hh else DOOR_H
        along_x = (x1 - x0) > (y1 - y0)
        sgn = 1 if swing[0] == "+" else -1
        if along_x:
            face = (y1 if sgn > 0 else y0) - sgn * LEAF_T / 2      # leaf sits flush with the face it swings towards
            ends = [(x0, (1, 0)), (x1, (-1, 0))]
            hinge = lambda a: [a, face]
            opn = [0, sgn]
            span = x1 - x0
        else:
            face = (x1 if sgn > 0 else x0) - sgn * LEAF_T / 2
            ends = [(y0, (0, 1)), (y1, (0, -1))]
            hinge = lambda a: [face, a]
            opn = [sgn, 0]
            span = y1 - y0
        use = ends if n == 2 else [ends[0] if end == "lo" else ends[1]]
        for a, d in use:
            out.append(dict(fl=fl, kind="hinge", hinge=hinge(a), close=list(d), open=opn,
                            w=round(span / n - 0.03, 3), h=h, t=0.12 if mat == "etched" else LEAF_T, z=LV[fl], mat=mat))
    # lift: centre-opening telescopic doors (two nested panels each side) on tracks just inside the shaft, behind
    # the wall face, so when open they stack beside the opening within the shaft instead of poking through the wall
    x0, y0, x1, y1 = LIFT_DOOR
    q = (x1 - x0) / 4                                            # 9" panels
    for fl in ("GF", "FF", "SF"):
        for (a, d, k, ty) in ((x0 + q, -1, 2, 0.6), (x0, -1, 1, 0.7), (x0 + 2 * q, 1, 2, 0.6), (x0 + 3 * q, 1, 1, 0.7)):
            out.append(dict(fl=fl, kind="slide", start=[a, y1 + ty - 0.5], dir=[1, 0], w=q + 0.02, h=DOOR_H, t=0.06,
                            z=LV[fl], travel=d * k * q * 0.96, mat="steel"))
    return out

scene = dict(building=[BW, BD], setback=SB, plot=m["plot"], levels=LV, boxes=boxes, labels=labels, doors=leaves(),
             slopes=SLOPES)
json.dump(scene, open("scene.json", "w"), separators=(",", ":"))
print(len(boxes), "boxes")
