"""Interior finishes: false ceilings with cove lighting, downlights, curtains, accent panels and plants.

Design intent (an architect's restraint rather than a showroom):
  * Living, dining and bedrooms get a 9" deep perimeter false ceiling with a recessed central tray. A warm
    LED cove washes the tray; flush square downlights sit in the perimeter band. The rooms keep 8'-9"
    at the edges and the full 9'-6" in the middle.
  * Kitchen, toilets, corridors and lobbies have no false ceiling, just a regular grid of downlights.
  * Sheer linen curtains stack beside the main glazing, hung from inside the false ceiling (no visible rods).
  * One accent per main room: a fluted timber headboard wall, a large artwork, an indoor plant.
"""

DROP = 0.75          # false ceiling depth below the slab (9")
SPOT = 0.33          # 4" square downlight


def dress(B, LV, CEIL, mask, greedy):
    def ceil(fl):
        return CEIL[fl] - LV[fl]           # clear height above the floor

    def spot(fl, x, y, z):                 # flush downlight, z is the underside it sits in
        h = SPOT / 2
        B(x - h, x + h, y - h, y + h, z - 0.02, z, "lamp", fl)

    def grid(fl, x0, y0, x1, y1, step=4.5, inset=1.25, z=None, skip=None):
        """Downlights on an even grid inside a room."""
        z = CEIL[fl] if z is None else z
        w, d = x1 - x0 - 2 * inset, y1 - y0 - 2 * inset
        nx, ny = max(1, round(w / step) + 1), max(1, round(d / step) + 1)
        for i in range(nx):
            for j in range(ny):
                x = x0 + inset + (w * i / (nx - 1) if nx > 1 else w / 2)
                y = y0 + inset + (d * j / (ny - 1) if ny > 1 else d / 2)
                if skip and skip(x, y):
                    continue
                spot(fl, x, y, z)

    def false_ceiling(fl, region, trays, mat="ceiling", ring=4.0, open_=()):
        """Bulkhead over `region` (list of rects) with recessed `trays`; cove LED round each tray,
        downlights in the band around it. `open_` trays are holes (a double-height void): the band frames
        them and gets downlights, but there's no tray ceiling or cove."""
        zc = CEIL[fl]
        zb = zc - DROP
        reg = mask(region) & ~mask(list(open_))
        board = reg & ~mask(trays)
        trays = list(trays) + list(open_)
        for (x0, x1, y0, y1) in greedy(board):
            B(x0, x1, y0, y1, zb, zc, mat, fl)
        for (tx0, ty0, tx1, ty1) in trays:
            # the tray ceiling, washed by the cove (lit finish, so it reads bright rather than in shadow)
            is_open = (tx0, ty0, tx1, ty1) in open_
            if not is_open:
                B(tx0, tx1, ty0, ty1, zc - 0.02, zc, "wash" if mat == "ceiling" else "acoustic", fl)
            # cove: a glowing strip along the top of each tray edge (hidden LED washing the tray ceiling)
            for (a0, a1, b0, b1) in ((tx0, tx1, ty0, ty0 + 0.05), (tx0, tx1, ty1 - 0.05, ty1),
                                     (tx0, tx0 + 0.05, ty0, ty1), (tx1 - 0.05, tx1, ty0, ty1)):
                if not is_open:
                    B(a0, a1, b0, b1, zc - 0.22, zc - 0.06, "cove", fl)
            # downlights in the band, ~0.85' outside the tray edge
            o = 0.85
            for (ax, ay, bx, by) in ((tx0, ty0 - o, tx1, ty0 - o), (tx0, ty1 + o, tx1, ty1 + o),
                                     (tx0 - o, ty0, tx0 - o, ty1), (tx1 + o, ty0, tx1 + o, ty1)):
                L = max(abs(bx - ax), abs(by - ay))
                n = max(1, round(L / ring))
                for k in range(n):
                    t = (k + 0.5) / n
                    x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                    i, j = int(x / 0.125), int(y / 0.125)
                    if 0 <= i < board.shape[0] and 0 <= j < board.shape[1] and board[i, j]:
                        spot(fl, x, y, zb)
        return zb

    def drape(fl, x0, x1, y0, y1, top):
        """A stacked sheer curtain: soft folds as alternating slim boxes."""
        z0 = LV[fl] + 0.05
        along_x = (x1 - x0) >= (y1 - y0)
        n = 6
        for k in range(n):
            if along_x:
                a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
                dy = 0.08 if k % 2 else 0
                B(a, b, y0 + dy, y1 - 0.08 + dy, z0, top, "drape", fl)
            else:
                a, b = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
                dx = 0.08 if k % 2 else 0
                B(x0 + dx, x1 - 0.08 + dx, a, b, z0, top, "drape", fl)

    def art(fl, x0, x1, y0, y1, z0, z1):
        """Framed canvas on a wall (thin in one direction)."""
        B(x0, x1, y0, y1, z0, z1, "wood", fl)          # frame (the canvas sits proud of it, facing +x)
        B(x1, x1 + 0.02, y0 + 0.15, y1 - 0.15, z0 + 0.15, z1 - 0.15, "canvas", fl)

    def pot(fl, x0, x1, y0, y1, h=1.4):
        B(x0, x1, y0, y1, LV[fl], LV[fl] + h, "planter", fl)

    # ====================== GROUND FLOOR: downlights only ======================
    g = "GF"
    grid(g, 0.75, 18.75, 12.75, 25.375)                         # staff kitchenette / living
    grid(g, 0.75, 25.75, 12.75, 35.75)                          # staff bedroom
    grid(g, 13.125, 18.75, 25.25, 22.125, step=4.0, inset=1.0)  # foyer: a single line down the middle
    grid(g, 13.125, 27.875, 18.125, 35.75, step=3.5, inset=1.1)  # toilet

    # ====================== FIRST FLOOR (self-contained home) ======================
    f = "FF"
    open_plan = [(0.75, 5.25, 11.125, 23.375), (11.125, 5.25, 19.875, 18.0), (19.875, 5.25, 25.25, 18.0),
                 (11.125, 18.0, 25.25, 22.125)]
    # the living has no tray: the SF slab is open above the sofa (double height), and the bulkhead frames it
    VOID = (13.125, 8.25, 21.625, 18.625)
    dining_tray = (2.25, 15.0, 7.25, 21.75)
    zb = false_ceiling(f, open_plan, [dining_tray], open_=[VOID])
    # kitchen sits under the flat part of the false ceiling: two rows of downlights over the counters
    for y in (6.75, 9.5, 12.25):
        spot(f, 2.6, y, zb)
    for x in (4.5, 7.25):
        spot(f, x, 6.9, zb)
    spot(f, 7.25, 10.25, zb)
    # pooja: two warm downlights over the mandir
    for x in (22.25, 24.25):
        spot(f, x, 6.0, zb)
    # FF bedroom
    bed_tray = (2.25, 25.25, 8.0, 34.25)
    zbb = false_ceiling(f, [(0.75, 23.75, 9.5, 35.75)], [bed_tray])
    grid(f, 9.875, 23.375, 12.75, 30.75, step=3.5, inset=1.0)   # corridor
    grid(f, 13.125, 27.875, 18.125, 35.75, step=3.5, inset=1.1)  # toilet
    # balcony and utility: downlights in the timber soffit
    soffit = LV["SF"] - 0.5 - 0.08
    for x in (13.5, 17.5, 21.5):
        spot(f, x, 2.4, soffit)
    spot(f, 5.5, 2.4, soffit)
    # curtains: living slider, dining window, bedroom side window
    drape(f, 12.0, 13.0, 5.25, 5.75, zb)
    drape(f, 18.5, 19.5, 5.25, 5.75, zb)
    drape(f, 0.75, 1.25, 15.25, 16.25, zb)
    drape(f, 0.75, 1.25, 20.75, 21.75, zb)
    drape(f, 0.75, 1.25, 26.5, 27.25, zbb)
    drape(f, 0.75, 1.25, 30.6, 31.6, zbb)
    # rear bedroom window sits behind the bed head: a Roman blind, folded up under the head
    B(2.5, 7.0, 35.5, 35.75, LV[f] + 6.4, LV[f] + 7.0, "drape", f)
    # plant by the balcony slider, beside the kitchen parapet
    pot(f, 11.6, 12.5, 5.9, 6.8)

    # ====================== SECOND FLOOR ======================
    s = "SF"
    zs = false_ceiling(s, [(0.75, 8.25, 12.75, 18.625)], [(2.25, 9.75, 9.25, 17.125)])            # bedroom
    # void: the roof slab soffit reads as one bright plane with a cove all round, and a cluster pendant
    # drops into the living, its lowest globe ~9'-8" above the FF floor
    vx0, vy0, vx1, vy1 = VOID
    zc = CEIL[s]
    B(vx0, vx1, vy0, vy1, zc - 0.02, zc, "wash", s)
    for (a0, a1, b0, b1) in ((vx0, vx1, vy0, vy0 + 0.05), (vx0, vx1, vy1 - 0.05, vy1),
                             (vx0, vx0 + 0.05, vy0, vy1), (vx1 - 0.05, vx1, vy0, vy1)):
        B(a0, a1, b0, b1, zc - 0.22, zc - 0.06, "cove", s)
    for (px, py, drop) in ((17.0, 12.75, 7.5), (18.2, 13.6, 8.6), (16.0, 13.9, 8.2), (17.4, 14.8, 9.0),
                           (18.6, 12.2, 9.4), (15.9, 12.3, 9.8), (17.9, 15.9, 8.0)):
        zb_ = zc - drop
        B(px - 0.02, px + 0.02, py - 0.02, py + 0.02, zb_ + 0.55, zc, "steel", s)        # drop rod
        B(px - 0.28, px + 0.28, py - 0.28, py + 0.28, zb_, zb_ + 0.55, "lamp", s)         # glowing globe
    # gallery: plain slab with a single line of downlights, plus the strip by the landing
    grid(s, 21.625, 8.25, 25.25, 18.625, step=3.5, inset=1.8)
    grid(s, 18.5, 18.625, 25.25, 22.5, step=3.5, inset=1.5)
    zt = false_ceiling(s, [(0.75, 19.0, 9.5, 35.75)], [(2.25, 20.5, 8.0, 34.25)], mat="acoustic")  # theatre: dark
    grid(s, 9.875, 19.0, 12.75, 31.5, step=4.0, inset=1.0)      # lobby
    grid(s, 13.125, 18.625, 18.5, 22.125, step=3.5, inset=1.2)  # passage
    grid(s, 13.125, 27.875, 18.125, 35.75, step=3.5, inset=1.1,
         skip=lambda x, y: 13.5 < x < 17.75 and 32.75 < y < 35.5)  # toilet, clear of the skylight
    soffit = LV["RF"] - 0.5 - 0.08
    for x in (4.0, 9.5, 15.0, 21.0):
        spot(s, x, 3.75, soffit)                                # SF balcony soffit (underside of the roof slab)
    # curtains: bedroom slider and side window, lounge slider
    drape(s, 1.6, 2.6, 8.25, 8.75, zs)
    drape(s, 9.6, 10.6, 8.25, 8.75, zs)
    drape(s, 0.75, 1.25, 10.25, 11.1, zs)
    drape(s, 0.75, 1.25, 15.9, 16.7, zs)
    # bedroom: fluted grey-blue headboard wall behind the bed, up into the false ceiling
    y0, y1 = 18.5, 18.625
    B(0.85, 10.05, y0, y1, LV[s], zs, "accent", s)                # fluted grey-blue headboard wall
    x = 0.95
    while x < 9.95:
        B(x, x + 0.04, y0 - 0.03, y0, LV[s] + 0.3, zs, "groove", s)
        x += 0.3
    # gallery: a tall plant by the landing
    pot(s, 24.3, 25.1, 18.2, 19.0)
