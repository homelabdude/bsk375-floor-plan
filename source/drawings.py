"""A3 portrait PDF drawing set at 1:50 (site plan 1:100), from the same model."""
import json, html, datetime, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import render                     # plan() and fi() from the fit check
fi, plan, m = render.fi, render.plan, render.m
sc = json.load(open("scene.json"))
PW, PD = m["plot"]; SB = m["setback"]; BW, BD = m["building"]
LV = sc["levels"]
MM50 = 304.8 / 50 / 10                # mm on paper per svg unit (10 units = 1 ft) at 1:50

def svg_mm(svg, scale_mm):
    vb = svg.split('viewBox="')[1].split('"')[0].split()
    w, h = float(vb[2]) * scale_mm, float(vb[3]) * scale_mm
    return svg.replace("<svg ", f'<svg width="{w:.1f}mm" height="{h:.1f}mm" ', 1), w, h

FILL = {"wall": "#ffffff", "slab": "#d9d4cb", "plinth": "#d9d4cb", "paving": "#e6e1d8", "stair": "#ffffff",
        "glass": "#b9d4e0", "rail": "#d4e6ee", "frame": "#2b2f33", "timber": "#b07a4a", "backing": "#4a3828",
        "planter": "#5a5f62", "car": "#f4f4f4", "stone": "#8c8276"}

def elevation():
    S = 10; top = 46.0
    bx = [b for b in sc["boxes"] if b[7] != "SITE" and b[6] != "car"]
    bx.sort(key=lambda b: -b[3])            # far first
    o = []
    for x0, x1, y0, y1, z0, z1, mat, fl in bx:
        op = ' fill-opacity=".55"' if mat in ("glass", "rail") else ""
        o.append(f'<rect x="{(SB["left"]+x0)*S:.1f}" y="{(top-z1)*S:.1f}" width="{(x1-x0)*S:.1f}" height="{(z1-z0)*S:.1f}" fill="{FILL.get(mat,"#fff")}"{op} stroke="#26343b" stroke-width=".35"/>')
    o.append(f'<line x1="-10" x2="{PW*S+10}" y1="{top*S}" y2="{top*S}" stroke="#13232b" stroke-width="1.6"/>')
    for n, z in (("GF +1'-6\"", 1.5), ("FF +12'-0\"", 12), ("SF +22'-0\"", 22), ("Roof +32'-0\"", 32), ("Head room +41'-6\"", 41.5)):
        yy = (top - z) * S
        o.append(f'<line x1="{(SB["left"]+BW)*S+6}" x2="{PW*S+40}" y1="{yy}" y2="{yy}" stroke="#e4572e" stroke-width=".6" stroke-dasharray="4 3"/>')
        o.append(f'<text x="{PW*S+42}" y="{yy+3}" class="dt">{html.escape(n)}</text>')
    o.append(f'<text x="{PW*S/2}" y="{top*S+16}" class="dt" text-anchor="middle">GROUND / ROAD ±0</text>')
    return f'<svg viewBox="-12 -10 {PW*S+150} {top*S+32}">{"".join(o)}</svg>'

def section(cx=21.78):
    S = 10; top = 46.0
    cut, beyond = [], []
    for b in sc["boxes"]:
        x0, x1, y0, y1, z0, z1, mat, fl = b
        if fl == "SITE" or mat == "car": continue
        if x0 < cx < x1: cut.append(b)
        elif x1 <= cx: beyond.append(b)
    beyond.sort(key=lambda b: b[1])
    X = lambda y: (SB["front"] + y) * S
    o = []
    for x0, x1, y0, y1, z0, z1, mat, fl in beyond:
        op = ' fill-opacity=".5"' if mat in ("glass", "rail") else ""
        o.append(f'<rect x="{X(y0):.1f}" y="{(top-z1)*S:.1f}" width="{(y1-y0)*S:.1f}" height="{(z1-z0)*S:.1f}" fill="{"#eef1f3" if mat in ("wall","slab","stair") else FILL.get(mat,"#fff")}"{op} stroke="#9aa7ac" stroke-width=".3"/>')
    for x0, x1, y0, y1, z0, z1, mat, fl in cut:
        o.append(f'<rect x="{X(y0):.1f}" y="{(top-z1)*S:.1f}" width="{(y1-y0)*S:.1f}" height="{(z1-z0)*S:.1f}" fill="#26343b"/>')
    o.append(f'<line x1="-10" x2="{PD*S+10}" y1="{top*S}" y2="{top*S}" stroke="#13232b" stroke-width="1.6"/>')
    for n, z in (("GF +1'-6\"", 1.5), ("FF +12'-0\"", 12), ("SF +22'-0\"", 22), ("Roof +32'-0\"", 32), ("+41'-6\"", 41.5)):
        yy = (top - z) * S
        o.append(f'<line x1="{PD*S-SB["rear"]*S+4}" x2="{PD*S+40}" y1="{yy}" y2="{yy}" stroke="#e4572e" stroke-width=".6" stroke-dasharray="4 3"/>')
        o.append(f'<text x="{PD*S+42}" y="{yy+3}" class="dt">{html.escape(n)}</text>')
    for (a, b, lab) in ((1.5, 12, "10'-6\""), (12, 22, "10'-0\""), (22, 32, "10'-0\"")):
        ya, yb = (top - a) * S, (top - b) * S
        o.append(f'<path d="M-6 {ya} V{yb} M-10 {ya} h8 M-10 {yb} h8" stroke="#13232b" stroke-width=".7" fill="none"/>')
        o.append(f'<text x="-9" y="{(ya+yb)/2}" class="dt" text-anchor="middle" transform="rotate(-90 -9 {(ya+yb)/2})">{lab}</text>')
    o.append(f'<text x="{X(0)}" y="{top*S+16}" class="dt">FRONT (EAST, ROAD)</text>')
    o.append(f'<text x="{X(BD)}" y="{top*S+16}" class="dt" text-anchor="end">REAR (WEST)</text>')
    return f'<svg viewBox="-22 -10 {PD*S+125} {top*S+32}">{"".join(o)}</svg>'

def siteplan():
    S = 10; o = []
    o.append(f'<rect x="-40" y="-10" width="{PW*S+80}" height="{PD*S+80}" fill="#eef3ea"/>')
    o.append(f'<rect x="0" y="0" width="{PW*S}" height="{PD*S}" fill="#f4f6f7" stroke="#13232b" stroke-width="1.6"/>')
    bx0, by0 = SB["left"] * S, SB["rear"] * S
    o.append(f'<rect x="{bx0}" y="{by0}" width="{BW*S}" height="{BD*S}" fill="#d9d4cb" stroke="#13232b" stroke-width="1.2"/>')
    o.append(f'<rect x="-40" y="{PD*S+6}" width="{PW*S+80}" height="40" fill="#3b474d"/><text x="{PW*S/2}" y="{PD*S+30}" class="rd" text-anchor="middle">ROAD · EAST · 30\' WIDE</text>')
    o.append(f'<text x="{PW*S/2}" y="{by0+BD*S/2-8}" class="nm" text-anchor="middle">G+2 DUPLEX</text><text x="{PW*S/2}" y="{by0+BD*S/2+8}" class="dm" text-anchor="middle">{fi(BW)} × {fi(BD)}</text>')
    for txt, x, y in ((f"{fi(SB['left'])}", bx0/2, PD*S/2), (f"{fi(SB['right'])}", PW*S-bx0/2, PD*S/2), (f"{fi(SB['rear'])}", PW*S/2, by0/2+3), (f"{fi(SB['front'])}", PW*S/2, PD*S-SB['front']*S/2+3)):
        o.append(f'<text x="{x}" y="{y}" class="sm" text-anchor="middle">{txt}</text>')
    o.append(f'<path d="M0 -4 H{PW*S}" stroke="#13232b" stroke-width=".7"/><text x="{PW*S/2}" y="-6" class="dt" text-anchor="middle">PLOT 30\'-0"</text>')
    o.append(f'<path d="M-4 0 V{PD*S}" stroke="#13232b" stroke-width=".7"/><text x="-8" y="{PD*S/2}" class="dt" text-anchor="middle" transform="rotate(-90 -8 {PD*S/2})">PLOT 40\'-0"</text>')
    o.append(f'<g transform="translate({PW*S+22} 20)"><path d="M-10 0 H10 M4 -6 L10 0 L4 6" stroke="#13232b" stroke-width="1.4" fill="none"/><text x="0" y="-9" class="dt" text-anchor="middle">N</text></g>')
    return f'<svg viewBox="-44 -16 {PW*S+88} {PD*S+66}">{"".join(o)}</svg>'

today = datetime.date(2026, 12, 14).strftime("%d %b %Y")
def tb(no, title, scale):
    return f'''<div class="tb"><div><b>G+2 east-facing duplex · 30'×40' plot</b><span>Concept design for discussion, not for construction or approval</span></div>
<div><b>{html.escape(title)}</b><span>Scale {scale} at A3 · dimensions in feet-inches, clear internal unless noted</span></div>
<div><b>Sheet {no} of 8</b><span>{today} · Rev C (v3 layout)</span></div></div>'''
def scalebar(mm_per_ft):
    seg = mm_per_ft * 5
    return f'''<div class="sb"><svg width="{seg*4+4:.1f}mm" height="9mm" viewBox="0 0 {seg*4+4:.2f} 9">{"".join(f'<rect x="{i*seg:.2f}" y="1" width="{seg:.2f}" height="2.2" fill="{"#13232b" if i%2==0 else "#fff"}" stroke="#13232b" stroke-width=".25"/><text x="{i*seg:.2f}" y="7.5" font-size="2.6">{i*5}\'</text>' for i in range(4))}<text x="{4*seg:.2f}" y="7.5" font-size="2.6">20\'</text></svg></div>'''

pages = []
s, w, h = svg_mm(siteplan(), MM50 / 2)
rows = [("Plot", "30'-0\" × 40'-0\" = 1,200 sq ft"), ("Setbacks used", "1'-6\" front · 2'-0\" sides and rear"),
        ("Building envelope", f"{fi(BW)} × {fi(BD)} = {BW*BD:.0f} sq ft per floor"),
        ("Enclosed built-up", f"GF {m['summary']['GF']['enclosed']:.0f} · FF {m['summary']['FF']['enclosed']:.0f} · SF {m['summary']['SF']['enclosed']:.0f} sq ft"),
        ("Floor to floor", "GF 10'-6\" · FF 10'-0\" · SF 10'-0\""), ("Roof slab", "+32'-0\" above road; head room top +41'-6\""),
        ("Parking", "2 large SUVs (5.0 m × 1.95 m) + 4'-10\" walkway"),
        ("Check with engineer", "Jan 2026 notified setbacks for a 30×40: 0.9 m front, 0.7 m rear, 0.7 m one side")]
dl = ["1 Site plan and project data", "2 Ground floor plan", "3 First floor plan", "4 Second floor plan", "5 Roof plan", "6 Front elevation", "7 Section A-A through stair", "8 Notes"]
pages.append(f'''<section><h1>Site plan</h1><div class="draw">{s}</div>{scalebar(304.8/100)}
<table>{"".join(f"<tr><th>{html.escape(a)}</th><td>{html.escape(b)}</td></tr>" for a,b in rows)}</table>
<p class="dl">Drawings: {" · ".join(dl)}</p>{tb(1,"Site plan and project data","1:100")}</section>''')
for i, k in enumerate(["GF", "FF", "SF", "RF"]):
    s, w, h = svg_mm(plan(k), MM50)
    f = m["floors"][k]
    pages.append(f'<section><h1>{f["title"]} plan</h1><p class="sub">{html.escape(f["subtitle"])}</p><div class="draw">{s}</div>{scalebar(304.8/50)}{tb(i+2, f["title"]+" plan", "1:50")}</section>')
s, w, h = svg_mm(elevation(), MM50)
pages.append(f'<section><h1>Front elevation (east)</h1><p class="sub">Compound wall and gate omitted for clarity. Finishes as read from the original render.</p><div class="draw">{s}</div>{scalebar(304.8/50)}{tb(6,"Front elevation","1:50")}</section>')
s, w, h = svg_mm(section(), MM50)
pages.append(f'<section><h1>Section A-A through the stair</h1><p class="sub">Cut through the stair, looking south. Dark fill is cut; grey is beyond.</p><div class="draw">{s}</div>{scalebar(304.8/50)}{tb(7,"Section A-A","1:50")}</section>')
notes = ["Concept layout agreed in fit check v3: open-plan first floor, lift and stair open into the living area, guest corridor to the first-floor toilet.",
         "Walls assumed 9\" (230 mm) external and 4½\" (115 mm) internal. Room sizes are clear internal dimensions.",
         "Stair: dog-leg, 18 risers per floor (about 7\" on the ground floor, 6⅔\" above), 10\" treads, 3'-3\" flights.",
         "Lift: 5'-0\" × 5'-0\" shaft for a compact home lift, opening to the front on every floor. Pit depth and overhead height to suit the chosen make.",
         "Parking assumes no mid-column between the cars: about 25' clear span, for the structural engineer to confirm.",
         "Not yet placed: sump, overhead tank, rainwater harvesting, sewer or septic line, services entry. These depend on site levels.",
         "Open points from the render comparison: second-floor front (glazing vs home theatre), the stone panel vs the lounge door, and the main door position.",
         "Setbacks used are the client's working figures. Confirm against the current Greater Bengaluru notified figures before submission."]
pages.append(f'<section><h1>Notes</h1><ol>{"".join(f"<li>{html.escape(n)}</li>" for n in notes)}</ol>{tb(8,"Notes","—")}</section>')

css = open("page.tpl.html").read().split("svg{width:100%;height:auto;display:block}")[1].split("</style>")[0]
doc = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@page{{size:A3 portrait;margin:0}}
body{{margin:0;font-family:Inter,"DejaVu Sans",Arial,sans-serif;color:#13232b}}
section{{box-sizing:border-box;width:297mm;height:420mm;padding:14mm 14mm 0;position:relative;page-break-after:always;overflow:hidden}}
h1{{font-size:20pt;margin:0 0 1mm}} .sub{{margin:0 0 4mm;color:#5b6b72;font-size:10pt}}
.draw{{display:flex;justify-content:center;margin-top:4mm}} .draw svg{{display:block}}
.sb{{display:flex;justify-content:center;margin-top:3mm}}
table{{border-collapse:collapse;margin:8mm auto 0;font-size:10pt;width:230mm}} th,td{{text-align:left;padding:2.2mm 3mm;border-bottom:.3mm solid #dde4e7}} th{{width:55mm;color:#5b6b72;font-weight:600}}
.dl{{width:230mm;margin:6mm auto 0;font-size:9pt;color:#5b6b72}}
ol{{font-size:11pt;line-height:1.6;max-width:240mm}} li{{margin-bottom:3mm}}
.tb{{position:absolute;left:14mm;right:14mm;bottom:12mm;display:grid;grid-template-columns:1.3fr 1.3fr .8fr;border:.5mm solid #13232b}}
.tb div{{padding:3mm 4mm;border-left:.3mm solid #13232b;font-size:9pt}} .tb div:first-child{{border-left:0}} .tb b{{display:block;font-size:10.5pt}} .tb span{{color:#5b6b72}}
{css}
</style></head><body>{"".join(pages)}</body></html>'''
open("drawings.html", "w").write(doc)
print("pages", len(pages))
