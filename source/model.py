"""Parametric model for the 30x40 east-facing G+2 duplex.
Single source of truth: units are FEET. Building coords: x across width (0 = left/south face),
y front-to-back (0 = front/east face, toward road). Plot coords = building + setback offset.
Later stages (IFC, DXF, 3D viewer) read the JSON this writes.
"""
import json, itertools

PLOT_W, PLOT_D = 30.0, 40.0
SETBACK = dict(front=1.5, rear=2.0, left=2.0, right=2.0)
EXT, INT = 0.75, 0.375          # 9" external, 4.5" internal walls
BW = PLOT_W - SETBACK["left"] - SETBACK["right"]    # 26
BD = PLOT_D - SETBACK["front"] - SETBACK["rear"]    # 36.5
PLINTH = 1.5
FLOOR_H = {"GF": 10.5, "FF": 10.0, "SF": 10.0}
SUV = (1.95 / 0.3048, 5.0 / 0.3048)   # design vehicle 1.95 m x 5.0 m body

# shared core (stacks on every floor)
LIFT = (13.125, 22.5, 18.125, 27.5)
LANDING = (18.5, 22.5, 25.25, 25.75)
STAIR = (18.5, 25.75, 25.25, 35.75)
WET = (13.125, 27.875, 18.125, 35.75)   # toilet stack behind lift
VOID = (13.125, 8.25, 21.625, 18.625)   # double-height opening in the SF slab over the FF living

def R(name, rect, kind="room", sketch=None, note=None, dims=None):
    return dict(name=name, rect=rect, kind=kind, sketch=sketch, note=note, dims=dims)

core = [R("Lift", LIFT, "core", "5'×5'"), R("Landing", LANDING, "circ"), R("Stair", STAIR, "stair", "~6' wide")]

floors = {
 "GF": dict(title="Ground floor", subtitle="Parking + servant 1BHK + foyer",
   enclosed=[(0, 18.0, BW, BD)],
   open=[dict(name="Covered parking", rect=(0, 0, BW, 18.0), kind="parking")],
   rooms=[
     R("Parking", (0.75, 0, 25.25, 18.0), "parking", "18'×18'", "Two big SUVs side by side, and a 4'-10\" walkway past them to the main door"),
     R("Foyer", (13.125, 18.75, 25.25, 22.125), "circ", "8'×14'", "The main door opens here, and it only leads to the lift and stair"),
     R("", (18.5, 22.125, 25.25, 22.5), "circ"),
     R("Kitchenette / living", (0.75, 18.75, 12.75, 25.375), "room", "10'×7'6\"", "Staff unit with its own door from the parking, so the house locks off completely"),
     R("Servant bedroom", (0.75, 25.75, 12.75, 35.75), "room", "10'×11'"),
     R("Toilet", WET, "wet", "5'×7'"),
   ] + core,
   doors=[(21.5, 18.0, 24.5, 18.75), (8.0, 18.0, 10.75, 18.75), (14.0, 22.125, 17.0, 22.5),
          (2.0, 25.375, 4.5, 25.75), (12.75, 29.0, 13.125, 31.5)]),
 "FF": dict(title="First floor", subtitle="Open-plan kitchen, dining and living + bedroom + pooja",
   enclosed=[(0, 4.5, BW, BD)],
   open=[dict(name="Balcony", rect=(0, 0, BW, 4.5), kind="open")],
   rooms=[
     R("Utility / wash", (0.75, 0.25, 10.5, 4.5), "open", None, "Kitchen end of the balcony: washing machine, vessel sink and drying rods, hidden from the street behind timber louvres. Solid door from the kitchen, opening out"),
     R("Balcony", (10.875, 0.25, 25.25, 4.5), "open", "20'×5'", "Off the living room through a glass slider, glass railing and planters"),
     R("Kitchen", (0.75, 5.25, 11.125, 13.25), "zone", "10'×12'", "Open kitchen; the counter run sits behind a 3'-6\" parapet facing the living room"),
     R("Dining", (0.75, 13.25, 11.125, 23.375), "zone", "10'×10'", "Four-seater, kept narrow so there's 3' to walk into the kitchen"),
     R("Living", (11.125, 5.25, 19.875, 18.0), "zone", "16'×14'", "L-shaped sofa facing an 80\" TV, under a double-height ceiling (19'-6\") lit from a tall window on the floor above; the lift and stair open straight into it", dims="14'-1½\" × 12'-9\""),
     R("", (19.875, 10.125, 25.25, 18.0), "room"),
     R("", (11.125, 18.0, 25.25, 22.125), "room"),
     R("", (11.125, 22.125, 12.75, 23.375), "room"),
     R("", (18.5, 22.125, 25.25, 22.5), "room"),
     R("Pooja", (19.875, 5.25, 25.25, 10.125), "room", "5'×4'-8\"", "North-east corner, mandir on the east wall. A slatted wooden enclosure, 7' tall, with a pair of etched-glass doors, rather than brick walls", dims="5'-2\" × 4'-8\""),
     R("Corridor", (9.875, 23.375, 12.75, 30.75), "circ", None, dims="2'-10½\" wide", note= "Guests get to the toilet without going through the bedroom"),
     R("Bedroom", (0.75, 23.75, 9.5, 35.75), "room", "14'×12'", "Bedroom with its own toilet; wardrobe niche at the back"),
     R("", (9.5, 31.125, 12.75, 35.75), "room"),
     R("Toilet", WET, "wet", "6'×8'", "Doors from the corridor and the bedroom; the bedroom door opens out so nothing inside can block it"),
   ] + core,
   above=[VOID],
   fixtures=[(0.75, 5.25, 2.75, 14.75), (2.75, 5.25, 11.125, 7.25), (9.125, 7.25, 11.125, 10.25), (8.625, 10.25, 11.125, 13.25),
              (11.125, 5.25, 11.5, 13.25), (19.875, 5.25, 20.075, 6.5), (19.875, 9.0, 20.075, 10.125), (20.075, 9.925, 25.25, 10.125)],
   doors=[(3.0, 4.5, 6.0, 5.25), (12.5, 4.5, 19.0, 5.25),
          (3.0, 23.375, 6.0, 23.75), (12.75, 28.0, 13.125, 30.5),
          (12.75, 31.125, 13.125, 33.625), (14.0, 22.125, 17.0, 22.5)]),
 "SF": dict(title="Second floor", subtitle="Bedroom onto the balcony + home theatre + gallery over the living",
   enclosed=[(0, 7.5, BW, BD)],
   open=[dict(name="Balcony", rect=(0, 0, BW, 7.5), kind="open")],
   rooms=[
     R("Balcony", (0.75, 0.25, 25.25, 7.5), "open", "20'×10'", "Covered by the roof slab above, with a glass railing and planters"),
     R("Bedroom", (0.75, 8.25, 12.75, 18.625), "room", "14'×12'", "Sliding door onto the balcony; back door to the lobby and the toilet"),
     R("Open to living below", VOID, "void", None, "The double-height void over the first-floor living, with a tall window onto the balcony", dims="8'-6\" × 10'-4½\""),
     R("Gallery", (21.625, 8.25, 25.25, 22.5), "circ", None, "The stair and lift arrive here and it runs to the balcony door, looking down into the living over a 3'-6\" glass rail", dims="3'-7½\" wide"),
     R("", (18.5, 18.625, 21.625, 22.5), "circ"),
     R("Passage", (12.75, 18.625, 18.5, 22.125), "circ"),
     R("Lobby", (9.875, 19.0, 12.75, 31.5), "circ", None, "Bedroom, theatre and toilet all open off it", dims="2'-10½\" wide"),
     R("Home theatre", (0.75, 19.0, 9.5, 35.75), "room", "16'×20'", "Windowless back corner; 2×2 recliners, back row on a raised step"),
     R("", (9.5, 31.875, 12.75, 35.75), "room"),
     R("Toilet", WET, "wet", "6'×8'", "Shared by the bedroom and the theatre; skylight over the shower"),
   ] + core,
   doors=[(22.0, 7.5, 24.75, 8.25),
          (12.75, 29.0, 13.125, 31.5), (14.0, 22.125, 17.0, 22.5),
          (2.5, 7.5, 9.5, 8.25), (10.125, 18.625, 12.625, 19.0), (9.5, 22.5, 9.875, 25.0)]),
 "RF": dict(title="Roof", subtitle="Roof pergola terrace + stair head room",
   enclosed=[(18.125, 22.125, BW, BD), (12.75, 22.125, 18.5, 27.875)],
   open=[dict(name="Roof terrace", rect=(0, 0, BW, BD), kind="open")],
   rooms=[
     R("Roof pergola terrace", (0.75, 0.75, 25.25, 21.75), "open", "(on roof in render)"),
     R("Head room", (18.5, 22.5, 25.25, 35.75), "stair"),
     R("Lift overhead", (13.125, 22.5, 18.125, 27.5), "core"),
     R("Open roof / tank", (0.75, 22.125, 12.375, 35.75), "open"),
   ],
   doors=[(19.0, 22.125, 24.0, 22.5)]),
}

def area(r): return (r[2]-r[0])*(r[3]-r[1])

def overlaps(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]) > 1e-6 and min(a[3], b[3]) - max(a[1], b[1]) > 1e-6

# sanity checks
for k, f in floors.items():
    rs = [r for r in f["rooms"] if not (k == "RF" and r["name"] == "Open roof / tank")]
    for a, b in itertools.combinations(rs, 2):
        if a["kind"] == "parking" or b["kind"] == "parking":
            continue
        assert not overlaps(a["rect"], b["rect"]), (k, a["name"], b["name"])
    for r in f["rooms"]:
        x0, y0, x1, y1 = r["rect"]
        assert 0 <= x0 < x1 <= BW and 0 <= y0 < y1 <= BD, (k, r["name"])

# stair check: 18 risers per floor, 9 per flight, 10" treads
for fl, h in FLOOR_H.items():
    riser_in = h * 12 / 18
    assert 6.0 <= riser_in <= 7.5, (fl, riser_in)
flight_run = 8 * 10 / 12
assert STAIR[1] + flight_run <= STAIR[3] - 3.0

# parking check
car_w, car_l = SUV
need_w = 2.0 + car_w + 3.0 + car_w + 2.0
assert need_w < 24.5 - 4.0, need_w

summary = {}
for k, f in floors.items():
    enc = sum(area(r) for r in f["enclosed"])
    opn = sum(area(o["rect"]) for o in f["open"]) if k != "RF" else 0
    summary[k] = dict(enclosed=enc, open=opn)

model = dict(units="ft", plot=[PLOT_W, PLOT_D], setback=SETBACK, building=[BW, BD],
             walls=dict(ext=EXT, int=INT), plinth=PLINTH, floor_heights=FLOOR_H,
             suv_ft=SUV, floors=floors, summary=summary)
json.dump(model, open("model.json", "w"), indent=1)
print("OK", BW, BD, "parking need width", round(need_w, 2), summary)
