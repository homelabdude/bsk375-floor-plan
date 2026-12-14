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
            # same wet stack on every floor; doors are on the left wall, so fittings go right and rear
            vanity(16.625, 18.125, 28.25, 30.25, "-x")
            wc(15.875, 18.125, 30.95, 32.35, "-x")
            box(15.75, 15.8, 33.0, 35.75, 0, 6.5, "glass")                  # shower screen
            box(15.8, 18.125, 33.0, 35.75, 0, 0.08, "plinth")               # shower tray
            box(17.2, 17.9, 34.9, 35.75, 6.4, 6.5, "steel")                 # rain shower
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
    g["sofa"](0.75, 3.5, 19.5, 24.0, "+x")                              # 2-seater under the window
    g["table"](4.25, 5.75, 20.75, 22.75, h=1.4)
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
    f["counter"](9.125, 11.125, 7.25, 12.75, "-x")                      # parapet run facing into the kitchen
    f["box"](11.125, 11.5, 5.25, 12.75, 0, 3.5, "wall")                 # 3'-6" parapet towards the living
    f["box"](11.05, 11.6, 5.25, 12.75, 3.5, 3.62, "counter")            # granite cap on the parapet
    # hob + chimney on the solid stretch of the left wall (window ends at 11'-6")
    f["box"](1.0, 2.45, 12.1, 14.4, 2.83, 2.87, "screen")               # 4-burner glass hob
    f["box"](0.75, 2.4, 12.0, 14.5, 5.6, 6.2, "steel")                  # chimney hood
    f["box"](0.75, 1.5, 12.9, 13.6, 6.2, 9.5, "steel")                  # chimney duct
    # sink under the front window
    f["box"](7.4, 9.4, 5.55, 6.9, 2.81, 2.84, "steel")
    f["box"](8.35, 8.45, 5.35, 5.55, 2.83, 3.6, "steel")                # tap
    f["box"](9.4, 10.9, 9.5, 11.0, 2.83, 3.85, "steel")                 # microwave on the parapet run
    # tall unit: fridge facing the kitchen, its back continues the parapet line as a screen to the living
    f["box"](8.5, 11.5, 12.75, 15.75, 0, 7.25, "cabinet")
    f["box"](8.45, 8.5, 13.0, 15.5, 0.35, 6.0, "steel")                 # fridge doors
    f["box"](8.45, 8.5, 14.22, 14.28, 0.35, 6.0, "backing")             # French-door split
    # wall cabinets over the left run, either side of the window
    f["box"](0.75, 1.95, 5.25, 6.9, 5.5, 8.0, "cabinet")
    f["box"](0.75, 1.95, 14.5, 14.75, 5.5, 8.0, "cabinet")
    # --- dining: 6-seater between the kitchen and the bedroom wall
    f["table"](2.25, 8.25, 16.75, 20.0)
    for cx in (3.25, 5.25, 7.25):
        f["chair"](cx, 16.0, "+y")
        f["chair"](cx, 20.75, "-y")
    f["box"](4.75, 5.75, 17.9, 18.85, 6.4, 7.2, "linen")                # pendant lamp
    f["box"](5.22, 5.28, 18.35, 18.4, 7.2, 9.5, "steel")
    # --- living: TV wall on the right (solid) wall, L sofa facing it
    f["box"](25.15, 25.25, 12.0, 20.0, 0, 9.0, "timber")                # fluted TV wall panel
    f["box"](23.9, 25.15, 12.5, 19.5, 0.6, 2.0, "furn")                 # floating TV cabinet
    f["box"](23.88, 23.9, 12.6, 19.4, 1.28, 1.32, "backing")
    f["box"](25.03, 25.15, 13.1, 18.9, 3.0, 6.27, "screen")             # 80" TV (5'-10" x 3'-3")
    f["sofa"](15.5, 18.5, 11.5, 19.5, "+x", arms=(False, True))         # 3 seats + corner
    f["sofa"](18.5, 22.0, 11.5, 14.5, "+y", arms=(False, True))         # 2-seat return
    f["box"](15.5, 18.5, 11.5, 12.3, 0, 2.8, "fabric")                  # corner back
    f["box"](16.2, 16.9, 13.6, 14.3, 1.45, 2.1, "fabric2")              # cushions
    f["box"](16.2, 16.9, 17.2, 17.9, 1.45, 2.1, "fabric2")
    f["box"](19.75, 21.75, 15.5, 19.0, 1.25, 1.4, "counter")            # centre table, stone top
    f["box"](20.0, 21.5, 15.75, 18.75, 0, 1.25, "furn")
    f["box"](17.75, 23.5, 12.25, 19.75, 0, 0.03, "rug")
    # pooja: mandir unit on the east wall
    f["box"](21.25, 24.25, 5.25, 6.75, 0, 2.5, "furn")
    f["box"](21.25, 24.25, 5.25, 5.4, 2.5, 6.5, "timber")
    f["box"](21.25, 24.25, 5.25, 6.5, 6.5, 6.75, "furn")
    # --- bedroom
    f["bed"](2.5, 7.5, 29.25, 35.75, "-y")
    f["side_table"](0.85, 2.35, 34.25, 35.75, "-y")
    f["side_table"](7.65, 9.15, 34.25, 35.75, "-y")
    f["wardrobe"](7.5, 9.5, 23.75, 28.75, "-x", mirror_door=0)
    f["dresser"](0.75, 2.25, 23.95, 26.45, "+x")
    f["toilet"]()

    # ====================== SECOND FLOOR (bedroom onto the terrace, theatre, lounge) ======================
    s = on("SF")
    # bedroom at the front: king bed on the back wall looking out through the terrace door
    s["bed"](2.5, 8.5, 12.125, 18.625, "-y")
    s["side_table"](0.85, 2.35, 17.125, 18.625, "-y")
    s["side_table"](8.55, 10.0, 17.125, 18.625, "-y")                  # clear of the lobby door at 10'-1½"
    s["wardrobe"](13.0, 18.125, 16.625, 18.625, "-y", mirror_door=1)
    s["dresser"](13.75, 16.25, 8.25, 9.75, "+y")
    s["box"](3.5, 9.5, 9.25, 11.75, 0, 0.03, "rug")
    # home theatre at the back-left: no windows, screen on the rear wall, two rows of recliners
    s["box"](1.25, 9.0, 35.65, 35.75, 2.0, 6.35, "screen")              # ~106" screen
    s["box"](1.25, 9.0, 34.75, 35.65, 0, 1.0, "furn")                   # speaker console
    s["box"](0.75, 9.5, 19.0, 22.5, 0, 0.6, "plinth")                   # riser for the back row
    for x in (0.875, 3.625, 6.375):
        s["sofa"](x, x + 2.75, 25.25, 28.25, "+y", mat="leather")
        s["sofa"](x, x + 2.75, 19.25, 22.25, "+y", mat="leather", dz=0.6)
    s["box"](10.0, 12.5, 34.25, 35.75, 0, 3.5, "furn")                  # AV rack / storage in the niche
    # family lounge: 3-seater under the window on the right wall
    s["sofa"](22.25, 25.25, 11.5, 17.5, "-x")
    s["side_table"](23.75, 25.25, 17.75, 19.25, "-x")
    s["toilet"]()
