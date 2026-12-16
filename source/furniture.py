"""Furniture and fittings for the 3D viewer. Building feet, z measured from each floor's finished level.

Each piece is placed by its footprint (x0, x1, y0, y1) and the direction its front faces:
  "-x" front faces the left (south) wall side, "+x" faces right (north),
  "-y" faces the road (front/east), "+y" faces the rear (west).
"""

def furnish(B, LV):
    def on(fl):
        z0 = LV[fl]

        def box(x0, x1, y0, y1, h0, h1, mat):
            B(x0, x1, y0, y1, z0 + h0, z0 + h1, mat, fl)

        def local(x0, x1, y0, y1, face):
            """Return P(u0, u1, v0, v1, h0, h1, mat): u runs across the front (left to right as you
            face the piece), v runs from the front face (0) back to the wall."""
            def P(u0, u1, v0, v1, h0, h1, mat):
                if face == "-x":   box(x0 + v0, x0 + v1, y1 - u1, y1 - u0, h0, h1, mat)
                elif face == "+x": box(x1 - v1, x1 - v0, y0 + u0, y0 + u1, h0, h1, mat)
                elif face == "-y": box(x0 + u0, x0 + u1, y0 + v0, y0 + v1, h0, h1, mat)
                else:              box(x1 - u1, x1 - u0, y1 - v1, y1 - v0, h0, h1, mat)
            W = (y1 - y0) if face in ("-x", "+x") else (x1 - x0)
            D = (x1 - x0) if face in ("-x", "+x") else (y1 - y0)
            return P, W, D

        # ---------- pieces ----------
        def bed(x0, x1, y0, y1, face, head_h=3.0):
            """face = direction the foot points."""
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0, D - 0.25, 0, 1.15, "furn")                       # base
            P(0.08, W - 0.08, 0.08, D - 0.3, 1.15, 1.85, "linen")       # mattress
            P(-0.04, W + 0.04, 0.3, 2.0, 1.85, 1.9, "fabric2")          # throw
            for a, b in ((0.3, W / 2 - 0.15), (W / 2 + 0.15, W - 0.3)):
                P(a, b, D - 1.75, D - 0.5, 1.85, 2.25, "linen")         # pillows
            P(-0.1, W + 0.1, D - 0.25, D, 0, head_h, "fabric")          # upholstered headboard

        def side_table(x0, x1, y0, y1, face, lamp=True):
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0, D, 0, 1.85, "furn")
            P(0.05, W - 0.05, -0.02, 0, 1.0, 1.05, "backing")           # drawer line
            if lamp:
                P(W / 2 - 0.12, W / 2 + 0.12, D / 2 - 0.12, D / 2 + 0.12, 1.85, 2.4, "steel")
                P(W / 2 - 0.4, W / 2 + 0.4, D / 2 - 0.4, D / 2 + 0.4, 2.4, 3.0, "linen")

        def wardrobe(x0, x1, y0, y1, face, mirror_door=0, h=7.5):
            """Sliding/hinged wardrobe; one shutter is a full-length dressing mirror."""
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0.03, D, 0, h, "furn")
            n = max(2, round(W / 1.75))
            for i in range(1, n):
                u = W * i / n
                P(u - 0.025, u + 0.025, 0, 0.03, 0.25, h - 0.1, "backing")
            P(0, W, 0, 0.03, 0, 0.25, "backing")                        # plinth shadow line
            for i in range(n):
                a, b = W * i / n, W * (i + 1) / n
                if i == mirror_door:
                    P(a + 0.12, b - 0.12, -0.02, 0, 0.6, h - 0.5, "mirror")
                else:
                    hu = b - 0.22 if i % 2 == 0 else a + 0.16
                    P(hu, hu + 0.06, -0.06, 0, 3.0, 4.6, "steel")       # handle

        def dresser(x0, x1, y0, y1, face):
            """Dressing table with a tall mirror on the wall above and a stool in front."""
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0, D, 2.0, 2.6, "furn")
            P(0.05, W - 0.05, 0.2, D, 0, 2.0, "furn")
            P(0.25, W - 0.25, D - 0.05, D, 3.0, 6.25, "mirror")
            P(0.35, W - 0.35, D - 0.08, D - 0.05, 2.9, 6.35, "furn")    # mirror frame
            P(W / 2 - 0.6, W / 2 + 0.6, -1.4, -0.4, 0, 1.5, "fabric")   # stool

        def sofa(x0, x1, y0, y1, face, arms=(True, True), back=True, mat="fabric", seat_h=1.45, dz=0.0):
            P0, W, D = local(x0, x1, y0, y1, face)
            P = lambda a, b, c, d, h0, h1, m: P0(a, b, c, d, h0 + dz, h1 + dz, m)
            P(0, W, 0.05, D, 0, seat_h - 0.35, mat)                     # plinth
            a0 = 0.55 if arms[0] else 0
            a1 = W - (0.55 if arms[1] else 0)
            P(a0, a1, 0, D - 0.8, seat_h - 0.35, seat_h, mat)           # seat cushion
            if back:
                P(0, W, D - 0.8, D, 0, 2.8, mat)
            if arms[0]: P(0, 0.55, 0, D, 0, 2.1, mat)
            if arms[1]: P(W - 0.55, W, 0, D, 0, 2.1, mat)

        def chair(cx, cy, face):
            s = 0.75
            P, W, D = local(cx - s, cx + s, cy - s, cy + s, face)
            for (u, v) in ((0.1, 0.1), (W - 0.2, 0.1), (0.1, D - 0.2), (W - 0.2, D - 0.2)):
                P(u, u + 0.1, v, v + 0.1, 0, 1.5, "furn")
            P(0, W, 0, D, 1.5, 1.62, "fabric")
            P(0.05, W - 0.05, D - 0.12, D, 1.62, 3.1, "furn")

        def table(x0, x1, y0, y1, h=2.5, top=0.12, mat="furn", leg=0.2):
            box(x0, x1, y0, y1, h - top, h, mat)
            for (lx, ly) in ((x0 + 0.15, y0 + 0.15), (x1 - 0.15 - leg, y0 + 0.15),
                             (x0 + 0.15, y1 - 0.15 - leg), (x1 - 0.15 - leg, y1 - 0.15 - leg)):
                box(lx, lx + leg, ly, ly + leg, 0, h - top, mat)

        def counter(x0, x1, y0, y1, face, top="counter"):
            """Base cabinets 2'-8" with a 2" granite top that overhangs the front by 1"."""
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0.25, D, 0, 0.33, "backing")                        # recessed plinth
            P(0, W, 0.05, D, 0.33, 2.67, "cabinet")
            n = max(1, round(W / 2.0))
            for i in range(1, n):
                u = W * i / n
                P(u - 0.02, u + 0.02, 0.03, 0.05, 0.33, 2.67, "backing")
            P(0, W, 0.03, 0.05, 1.95, 1.99, "backing")                  # drawer line
            P(0, W, -0.08, D, 2.67, 2.83, top)

        def wc(x0, x1, y0, y1, face):
            P, W, D = local(x0, x1, y0, y1, face)
            P(W / 2 - 0.6, W / 2 + 0.6, 0, D - 0.4, 0.9, 1.35, "porcelain")   # wall-hung bowl
            P(0.05, W - 0.05, D - 0.4, D, 0, 3.4, "porcelain")                # concealed cistern panel
            P(W / 2 - 0.2, W / 2 + 0.2, D - 0.42, D - 0.4, 2.9, 3.1, "steel")  # flush plate

        def vanity(x0, x1, y0, y1, face):
            P, W, D = local(x0, x1, y0, y1, face)
            P(0, W, 0, D, 1.6, 2.6, "furn")
            P(0.25, W - 0.25, 0.2, D - 0.25, 2.6, 2.95, "porcelain")          # counter basin
            P(W / 2 - 0.05, W / 2 + 0.05, D - 0.25, D - 0.1, 2.95, 3.5, "steel")
            P(0.1, W - 0.1, D - 0.04, D, 3.6, 6.0, "mirror")

        def toilet():
            # same wet stack on every floor; doors are on the left wall, so basin and WC go on the right,
            # shower across the back: fixed glass between the WC and the shower, open on the left (walk-in, ~5' x 3')
            vanity(16.625, 18.125, 28.25, 30.25, "-x")
            wc(15.875, 18.125, 30.85, 32.25, "-x")
            box(15.25, 18.125, 32.6, 32.65, 0, 6.5, "glass")                # fixed glass: WC | shower
            box(13.125, 18.125, 32.65, 35.75, 0, 0.06, "plinth")            # sloped shower floor / drain zone
            box(15.9, 16.6, 34.6, 35.3, 6.4, 6.5, "steel")                  # rain shower
            box(17.4, 18.125, 33.6, 35.0, 1.4, 1.55, "porcelain")           # fold-down seat
        return dict(box=box, bed=bed, side_table=side_table, wardrobe=wardrobe, dresser=dresser,
                    sofa=sofa, chair=chair, table=table, counter=counter, toilet=toilet, local=local)

    # ====================== GROUND FLOOR (servant 1BHK) ======================
    g = on("GF")
    # kitchenette on the wall against the foyer: 2-burner hob + sink, compact fridge at the end
    g["counter"](10.75, 12.75, 19.0, 23.0, "-x")
    g["box"](11.0, 12.4, 19.5, 20.9, 2.83, 2.87, "screen")              # hob
    g["box"](11.1, 12.4, 21.6, 22.8, 2.81, 2.84, "steel")               # sink
    g["box"](12.4, 12.55, 22.15, 22.25, 2.83, 3.5, "steel")             # tap
    g["box"](10.5, 12.75, 23.05, 25.3, 0, 5.75, "steel")                # fridge
    # two moulded fibre chairs either side of a small tea table, clear of the bedroom door (x 2-4.5)
    def fibre_chair(cx, cy, face):
        P, W, D = g["local"](cx - 0.85, cx + 0.85, cy - 0.85, cy + 0.85, face)
        for (u, v) in ((0.2, 0.2), (W - 0.27, 0.2), (0.2, D - 0.27), (W - 0.27, D - 0.27)):
            P(u, u + 0.07, v, v + 0.07, 0, 1.45, "steel")             # slim legs
        P(0.05, W - 0.05, 0.05, D - 0.05, 1.45, 1.55, "fibre")        # seat shell
        P(0.05, W - 0.05, D - 0.2, D - 0.05, 1.55, 2.9, "fibre")      # moulded back
        for u in (0.05, W - 0.17):
            P(u, u + 0.12, 0.35, D - 0.2, 1.55, 2.3, "fibre")         # arms flowing into the back
    g["table"](3.75, 5.25, 20.25, 22.25, h=1.4)
    fibre_chair(2.55, 21.25, "+x")
    fibre_chair(6.45, 21.25, "-x")
    # servant bedroom
    g["bed"](4.0, 8.5, 29.25, 35.75, "-y")
    g["side_table"](2.35, 3.85, 34.25, 35.75, "-y")
    g["side_table"](8.65, 10.15, 34.25, 35.75, "-y")
    g["wardrobe"](10.75, 12.75, 32.0, 35.75, "-x", mirror_door=0)
    g["toilet"]()

    # ====================== FIRST FLOOR (kitchen, dining, living, bedroom, pooja) ======================
    f = on("FF")
    # --- open kitchen: L along the left wall + front wall, counter run facing the living behind a parapet
    f["counter"](0.75, 2.75, 5.25, 14.75, "+x")                         # left wall run (hob end at the back)
    f["counter"](6.0, 11.125, 5.25, 7.25, "+y")                         # front wall run under the window (sink)
    f["counter"](9.125, 11.125, 7.25, 10.25, "-x")                      # parapet run facing into the kitchen
    f["box"](11.125, 11.5, 5.25, 13.25, 0, 3.5, "wall")                 # 3'-6" parapet towards the living
    f["box"](11.05, 11.6, 5.25, 13.25, 3.5, 3.62, "counter")            # granite cap on the parapet
    # hob + chimney on the solid stretch of the left wall (window ends at 11'-6")
    f["box"](1.0, 2.45, 12.1, 14.4, 2.83, 2.87, "screen")               # 4-burner glass hob
    f["box"](0.75, 2.4, 12.0, 14.5, 5.6, 6.2, "steel")                  # chimney hood
    f["box"](0.75, 1.5, 12.9, 13.6, 6.2, 9.5, "steel")                  # chimney duct
    # sink under the front window
    f["box"](7.4, 9.4, 5.55, 6.9, 2.81, 2.84, "steel")
    f["box"](8.35, 8.45, 5.35, 5.55, 2.83, 3.6, "steel")                # tap
    f["box"](9.4, 10.9, 7.7, 9.2, 2.83, 3.85, "steel")                  # microwave on the parapet run
    # tall unit: fridge facing the kitchen, its back continues the parapet line as a screen to the living
    f["box"](8.625, 11.125, 10.25, 13.25, 0, 7.25, "cabinet")           # tall unit inside the kitchen line
    f["box"](8.575, 8.625, 10.45, 13.05, 0.35, 6.0, "steel")            # fridge doors
    f["box"](8.57, 8.575, 11.72, 11.78, 0.35, 6.0, "backing")           # French-door split
    # wall cabinets over the left run, either side of the window
    f["box"](0.75, 1.95, 5.25, 6.9, 5.5, 8.0, "lacquer")
    f["box"](0.75, 1.95, 14.5, 14.75, 5.5, 8.0, "lacquer")
    # --- utility / wash area (kitchen end of the balcony): machine, vessel-wash sink, ceiling drying rods
    f["box"](0.85, 2.85, 2.45, 4.45, 0, 2.8, "porcelain")             # front-load washing machine
    f["box"](1.35, 2.35, 2.41, 2.45, 0.9, 1.9, "screen")                # machine door
    f["counter"](6.25, 10.45, 2.5, 4.5, "-y")                           # wash counter under the kitchen window
    f["box"](7.0, 9.25, 2.85, 4.2, 2.81, 2.84, "steel")                 # deep vessel sink
    f["box"](8.1, 8.2, 4.2, 4.4, 2.83, 3.6, "steel")
    for y in (1.0, 1.6, 2.2, 2.8, 3.4):
        f["box"](0.9, 10.2, y, y + 0.06, 8.2, 8.26, "steel")            # pulley drying rods
    # --- dining: 6-seater between the kitchen and the bedroom wall
    # 5' x 3' table along the left wall: seats 4 (6 with end chairs), leaves 3' clear into the kitchen,
    # 2' to the bedroom door, and a 4'+ lane from the living room past the fridge
    f["table"](3.25, 6.25, 16.25, 21.25)
    for cy in (17.5, 20.0):
        f["chair"](2.5, cy, "+x")
        f["chair"](7.0, cy, "-x")
    f["box"](4.25, 5.25, 18.25, 19.25, 6.4, 7.2, "linen")               # pendant lamp
    f["box"](4.72, 4.78, 18.72, 18.78, 7.2, 9.5, "steel")
    # --- living: TV wall on the right (solid) wall, L sofa facing it
    f["box"](25.15, 25.25, 12.0, 20.0, 0, 8.75, "accent")               # fluted grey-blue TV wall panel, up into the false ceiling
    y = 12.2
    while y < 19.9:
        if not 12.9 < y < 19.1:
            f["box"](25.12, 25.15, y, y + 0.05, 0.1, 8.75, "groove")
        y += 0.3
    f["box"](23.9, 25.15, 12.5, 19.5, 0.6, 2.0, "furn")                 # floating TV cabinet
    f["box"](23.88, 23.9, 12.6, 19.4, 1.28, 1.32, "backing")
    f["box"](25.03, 25.15, 13.1, 18.9, 3.0, 6.27, "screen")             # 80" TV (5'-10" x 3'-3")
    f["sofa"](15.5, 18.5, 11.5, 19.5, "+x", arms=(False, True))         # 3 seats + corner
    f["sofa"](18.5, 22.0, 11.5, 14.5, "+y", arms=(True, False))         # 2-seat return, arm at the open (pooja) end
    f["box"](15.5, 18.5, 11.5, 12.3, 0, 2.8, "fabric")                  # corner back
    f["box"](16.2, 16.9, 13.6, 14.3, 1.45, 2.1, "fabric2")              # cushions
    f["box"](16.2, 16.9, 17.2, 17.9, 1.45, 2.1, "fabric2")
    f["box"](19.75, 21.75, 15.5, 19.0, 1.25, 1.4, "counter")            # centre table, stone top
    f["box"](20.0, 21.5, 15.75, 18.75, 0, 1.25, "furn")
    f["box"](17.75, 23.5, 12.25, 19.75, 0, 0.03, "rug")
    # pooja: wooden enclosure on the two living-room sides instead of 4½" brick. Walnut frame, open teak slats
    # (jali feel: light and the lamp glow pass through), mid rail, stepped crown; 7' tall, so it stays well clear
    # of the false-ceiling band (1'-9" gap) and reads as a piece of joinery rather than a room.
    PX0, PY1, T, H = 19.875, 10.125, 0.2, 7.0             # outer faces of the old walls; 2.4" thick panels
    DY0, DY1 = 6.5, 9.0                                   # door opening on the living side (pair of leaves)
    f["box"](PX0, PX0 + 0.3, PY1 - 0.3, PY1, 0, H, "furn")                # corner post
    f["box"](PX0, PX0 + T, 5.25, 5.55, 0, H, "furn")                      # post against the front wall
    f["box"](24.95, 25.25, PY1 - T, PY1, 0, H, "furn")                    # post against the right wall
    for (y0, y1) in ((5.55, DY0), (DY1, PY1 - 0.3)):                       # side wall, either side of the door
        f["box"](PX0, PX0 + T, y0, y1, 0, 0.45, "furn")                   # plinth
        f["box"](PX0, PX0 + T, y0, y1, 3.0, 3.15, "furn")                 # mid rail
        y = y0 + 0.08
        while y + 0.12 <= y1 - 0.05:
            f["box"](PX0 + 0.04, PX0 + T - 0.04, y, y + 0.12, 0.45, H - 0.5, "timber"); y += 0.26
    f["box"](PX0, PX0 + T, DY0 - 0.1, DY0, 0, H, "furn")                  # door jambs
    f["box"](PX0, PX0 + T, DY1, DY1 + 0.1, 0, H, "furn")
    f["box"](PX0, PX0 + T, DY0, DY1, 6.25, H - 0.5, "furn")               # header over the 6'-3" glass doors
    f["box"](PX0 + 0.3, 24.95, PY1 - T, PY1, 0, 0.45, "furn")             # back wall
    f["box"](PX0 + 0.3, 24.95, PY1 - T, PY1, 3.0, 3.15, "furn")
    x = PX0 + 0.38
    while x + 0.12 <= 24.9:
        f["box"](x, x + 0.12, PY1 - T + 0.04, PY1 - 0.04, 0.45, H - 0.5, "timber"); x += 0.26
    f["box"](PX0, PX0 + T, 5.25, PY1, H - 0.5, H - 0.25, "furn")          # top rails
    f["box"](PX0, 25.25, PY1 - T, PY1, H - 0.5, H - 0.25, "furn")
    f["box"](PX0 - 0.1, PX0 + T + 0.1, 5.25, PY1 + 0.1, H - 0.25, H - 0.1, "furn")   # stepped crown: a wider band...
    f["box"](PX0 - 0.1, 25.25, PY1 - T - 0.1, PY1 + 0.1, H - 0.25, H - 0.1, "furn")
    f["box"](PX0 - 0.04, PX0 + T + 0.04, 5.25, PY1 + 0.04, H - 0.1, H, "timber")   # ...and a slimmer teak cap on top
    f["box"](PX0 - 0.04, 25.25, PY1 - T - 0.04, PY1 + 0.04, H - 0.1, H, "timber")
    f["box"](PX0 + T, PX0 + T + 0.05, 5.4, PY1 - T, H - 0.75, H - 0.6, "cove")       # warm LED strip inside the crown
    f["box"](PX0 + T, 25.1, PY1 - T - 0.05, PY1 - T, H - 0.75, H - 0.6, "cove")
    # mandir unit on the east wall
    f["box"](21.75, 24.75, 5.25, 6.75, 0, 2.5, "furn")                 # clear of the pooja door leaves
    f["box"](21.75, 24.75, 5.25, 5.4, 2.5, 6.5, "timber")
    f["box"](21.75, 24.75, 5.25, 6.5, 6.5, 6.75, "furn")
    # --- bedroom
    f["bed"](2.5, 7.5, 29.25, 35.75, "-y")
    f["side_table"](0.85, 2.35, 34.25, 35.75, "-y")
    f["side_table"](7.65, 9.15, 34.25, 35.75, "-y")
    f["wardrobe"](7.5, 9.5, 23.75, 26.75, "-x", mirror_door=0)           # 3' unit: 2'-6" clear to the bed corner
    f["wardrobe"](9.55, 12.7, 33.75, 35.75, "-y", mirror_door=1)         # + 3'-2" unit in the toilet niche (more storage overall)
    f["dresser"](0.75, 2.25, 23.95, 26.45, "+x")
    f["toilet"]()

    # ====================== SECOND FLOOR (bedroom onto the balcony, theatre, gallery) ======================
    s = on("SF")
    # bedroom at the front: king bed on the back wall looking out through the balcony door
    s["bed"](2.5, 8.5, 12.125, 18.625, "-y")
    s["side_table"](0.85, 2.35, 17.125, 18.625, "-y")
    s["side_table"](8.55, 10.0, 17.125, 18.625, "-y")                  # clear of the lobby door at 10'-1½"
    # right wall (the void is behind it): one 6' wardrobe run towards the front, 4' clear of the lobby door;
    # its middle shutter is a full-length mirror, so there's no separate dressing table
    s["wardrobe"](10.75, 12.75, 8.5, 14.5, "-x", mirror_door=1)
    s["box"](3.5, 9.5, 9.25, 11.75, 0, 0.03, "rug")
    # home theatre at the back-left: no windows, screen on the rear wall, two rows of recliners
    # 2 x 2 recliners against the left side, 2'-6" aisle along the right from the door; back pair on a 7" riser
    s["box"](1.0, 8.0, 35.65, 35.75, 2.0, 5.95, "screen")               # ~96" screen, centred on the seats
    s["box"](1.0, 8.0, 34.75, 35.65, 0, 1.0, "furn")                    # speaker console
    s["box"](0.75, 7.0, 19.0, 22.5, 0, 0.6, "plinth")                   # riser for the back row
    s["box"](7.0, 7.1, 19.0, 22.5, 0.6, 3.0, "steel")                   # handrail post at the riser edge
    for x in (1.5, 4.25):
        s["sofa"](x, x + 2.75, 25.25, 28.25, "+y", mat="leather")
        s["sofa"](x, x + 2.75, 19.25, 22.25, "+y", mat="leather", dz=0.6)
    s["box"](10.0, 12.5, 34.25, 35.75, 0, 3.5, "furn")                  # AV rack / storage in the niche
    # gallery over the living: a slim bench under the side window
    s["box"](24.0, 25.25, 11.5, 16.5, 0, 1.5, "furn")
    s["box"](24.05, 25.25, 11.6, 16.4, 1.5, 1.75, "fabric2")
    s["toilet"]()
