import json, html
m = json.load(open("model.json"))
PW, PD = m["plot"]; SB = m["setback"]; BW, BD = m["building"]
S = 10  # svg units per foot

def fi(v):
    tot = round(v * 24) / 2  # nearest half inch
    ft, inch = int(tot // 12), tot - 12 * int(tot // 12)
    inch = int(inch) if inch == int(inch) else inch
    return f"{ft}'-{inch}\""

def X(x): return (SB["left"] + x) * S
def Y(y): return (PD - SB["front"] - y) * S
def rect(r, cls, extra=""):
    x0, y0, x1, y1 = r
    return f'<rect class="{cls}" x="{X(x0):.2f}" y="{Y(y1):.2f}" width="{(x1-x0)*S:.2f}" height="{(y1-y0)*S:.2f}" {extra}/>'

def text(x, y, s, cls="lb", extra=""):
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" {extra}>{html.escape(s)}</text>'

def plan(key):
    f = m["floors"][key]; o = []
    o.append(f'<rect class="plot" x="0" y="0" width="{PW*S}" height="{PD*S}"/>')
    for op in f["open"]:
        o.append(rect(op["rect"], "k-parking" if op["kind"]=="parking" else "openz"))
    for e in f["enclosed"]:
        o.append(rect(e, "wall"))
    for r in f["rooms"]:
        o.append(rect(r["rect"], "k-" + r["kind"]))
    for r in f["rooms"]:                         # double-height void: crossed, like an opening in the slab
        if r["kind"] == "void":
            x0, y0, x1, y1 = r["rect"]
            o.append(f'<path class="vx" d="M{X(x0):.1f} {Y(y0):.1f} L{X(x1):.1f} {Y(y1):.1f} M{X(x0):.1f} {Y(y1):.1f} L{X(x1):.1f} {Y(y0):.1f}"/>')
    for a in f.get("above", []):                 # what's open above this floor, dashed
        o.append(rect(a, "above"))
        x0, y0, x1, y1 = a
        o.append(text(X((x0 + x1) / 2), Y(y0) - 4, "double height above", "sm", 'text-anchor="middle"'))
    for fx in f.get("fixtures", []):
        o.append(rect(fx, "fix"))
    for d in f["doors"]:
        o.append(rect(d, "door"))
    # stair treads + arrows
    if key != "RF":
        x0, y0, x1, y1 = m["floors"]["GF"]["rooms"][-1]["rect"]
        mid = (x0 + x1) / 2
        o.append(f'<line class="tr" x1="{X(mid):.1f}" y1="{Y(y0):.1f}" x2="{X(mid):.1f}" y2="{Y(y0+80/12):.1f}"/>')
        for i in range(9):
            yy = y0 + i * 10 / 12
            o.append(f'<line class="tr" x1="{X(x0):.1f}" y1="{Y(yy):.1f}" x2="{X(x1):.1f}" y2="{Y(yy):.1f}"/>')
        o.append(f'<path class="arr" d="M{X(x0+1.6):.1f} {Y(y0+0.4):.1f} V{Y(y0+7.6):.1f} H{X(x1-1.6):.1f} V{Y(y0+0.6):.1f}"/>')
        o.append(text(X(x0+1.6), Y(y0)+11, "UP", "sm", 'text-anchor="middle"'))
    # pergola slats
    if key == "RF":
        pr = (1.5, 1.5, 24.5, 16.0)
        xx = pr[0]
        while xx <= pr[2]:
            o.append(f'<line class="perg" x1="{X(xx):.1f}" y1="{Y(pr[1]):.1f}" x2="{X(xx):.1f}" y2="{Y(pr[3]):.1f}"/>')
            xx += 1.0
    # cars
    if key == "GF":
        cw, cl = m["suv_ft"]
        for cx in (2.75, 2.75 + cw + 3.0):
            o.append(rect((cx, 0.5, cx + cw, 0.5 + cl), "car", 'rx="9"'))
            o.append(rect((cx + 0.6, 9.5, cx + cw - 0.6, 12.5), "carg", 'rx="3"'))
        for cx in (0, BW - 0.75):
            o.append(rect((cx, 0, cx + 0.75, 0.75), "col"))
        o.append(text(X(22.9), Y(9.5), "walkway", "sm", f'text-anchor="middle" transform="rotate(-90 {X(22.9):.1f} {Y(9.5):.1f})"'))
    # labels
    for r in f["rooms"]:
        if not r["name"] or r["name"] in ("Landing",):
            continue
        x0, y0, x1, y1 = r["rect"]; w, d = x1 - x0, y1 - y0
        cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        if r["kind"] == "parking":
            o.append(text(X(BW/2), Y(17.25)+3, f"Parking  {fi(w)} × {fi(d)}", "nm", 'text-anchor="middle"'))
            continue
        if r["kind"] == "stair":
            cx, cy = X(x0 + w * 0.75), Y(y1 - 1.6)
        small = w < 6.0 or d < 4.5
        if w < 4 and r.get("dims"):
            o.append(text(cx, cy, f'{r["name"]} · {r["dims"]}', "nm sm", f'text-anchor="middle" transform="rotate(-90 {cx:.1f} {cy:.1f})"'))
            continue
        o.append(text(cx, cy - 2, r["name"], "nm sm" if small else "nm", 'text-anchor="middle"'))
        if r["kind"] not in ("stair",) and r["name"] not in ("Lift overhead", "Open roof / tank"):
            if small and r.get("dims"):
                o.append(text(cx, cy + 9, r["dims"], "dm sm2", f'text-anchor="middle" transform="rotate(-90 {cx:.1f} {cy+9:.1f})"' if w < 4 else 'text-anchor="middle"'))
            elif small:
                o.append(text(cx, cy + 8, f"{fi(w)} ×", "dm sm2", 'text-anchor="middle"'))
                o.append(text(cx, cy + 16, fi(d), "dm sm2", 'text-anchor="middle"'))
            else:
                o.append(text(cx, cy + 11, r.get("dims") or f"{fi(w)} × {fi(d)}", "dm", 'text-anchor="middle"'))
    # dimensions
    o.append(f'<path class="dim" d="M{X(0)} -14 H{X(BW)} M{X(0)} -19 v10 M{X(BW)} -19 v10"/>')
    o.append(text(X(BW/2), -19, f"Building {fi(BW)}", "dt", 'text-anchor="middle"'))
    o.append(f'<path class="dim" d="M-14 {Y(0)} V{Y(BD)} M-19 {Y(0)} h10 M-19 {Y(BD)} h10"/>')
    o.append(text(-19, Y(BD/2), f"{fi(BD)}", "dt", f'text-anchor="middle" transform="rotate(-90 -19 {Y(BD/2):.1f})"'))
    o.append(text(X(-SB["left"]/2), 12, fi(SB["left"]), "sm", 'text-anchor="middle"'))
    o.append(text(X(BW+SB["right"]/2), 12, fi(SB["right"]), "sm", 'text-anchor="middle"'))
    o.append(text(X(BW/2), Y(BD)-5, f"rear setback {fi(SB['rear'])}", "sm", 'text-anchor="middle"'))
    o.append(text(X(BW/2), PD*S - 3, f"front setback {fi(SB['front'])}", "sm", 'text-anchor="middle"'))
    o.append(f'<rect class="road" x="-30" y="{PD*S+8}" width="{PW*S+60}" height="22"/>')
    o.append(text(PW*S/2, PD*S+23, "ROAD · EAST · 30' wide", "rd", 'text-anchor="middle"'))
    o.append(f'<g transform="translate({PW*S+22} 40)"><path class="na" d="M-10 0 H10 M4 -6 L10 0 L4 6"/>{text(0,-10,"N","dt",chr(32)+"text-anchor=\"middle\"")}</g>')
    return f'<svg viewBox="-34 -30 {PW*S+68} {PD*S+62}" role="img" aria-label="{html.escape(f["title"])} plan">{"".join(o)}</svg>'

order = ["GF", "FF", "SF", "RF"]
plans = "".join(
    f'<figure><figcaption><b>{m["floors"][k]["title"]}</b> <span>{m["floors"][k]["subtitle"]}</span></figcaption>{plan(k)}</figure>'
    for k in order)

rows = []
for k in ("GF", "FF", "SF", "RF"):
    for r in m["floors"][k]["rooms"]:
        if r["kind"] in ("core", "stair") or r["name"] in ("", "Landing", "Lobby", "Passage", "Corridor", "Open roof / tank", "Lift overhead", "Head room"):
            continue
        x0, y0, x1, y1 = r["rect"]
        rows.append((m["floors"][k]["title"], r["name"], r["sketch"] or "—", r.get("dims") or f"{fi(x1-x0)} × {fi(y1-y0)}", r["note"] or ""))
table = "".join(f"<tr><td>{a}</td><td>{html.escape(b)}</td><td>{html.escape(c)}</td><td><b>{html.escape(d)}</b></td><td>{html.escape(e)}</td></tr>" for a, b, c, d, e in rows)

s = m["summary"]
fh = m["floor_heights"]
lv_ff = m["plinth"] + fh["GF"]; lv_sf = lv_ff + fh["FF"]; lv_rf = lv_sf + fh["SF"]
data = dict(fi=fi, BW=BW, BD=BD, s=s, lv_ff=lv_ff, lv_sf=lv_sf, lv_rf=lv_rf)

tpl = open("page.tpl.html").read()
out = (tpl.replace("{{PLANS}}", plans).replace("{{TABLE}}", table)
          .replace("{{ENV}}", f"{fi(BW)} × {fi(BD)}")
          .replace("{{FOOT}}", f"{BW*BD:.0f}")
          .replace("{{GF}}", f"{s['GF']['enclosed']:.0f}").replace("{{FF}}", f"{s['FF']['enclosed']:.0f}")
          .replace("{{SF}}", f"{s['SF']['enclosed']:.0f}")
          .replace("{{TOT}}", f"{s['GF']['enclosed']+s['FF']['enclosed']+s['SF']['enclosed']:.0f}")
          .replace("{{LFF}}", fi(lv_ff)).replace("{{LSF}}", fi(lv_sf)).replace("{{LRF}}", fi(lv_rf))
          .replace("{{LMT}}", fi(lv_rf + 9.5)))
open("index.html", "w").write(out)
print("written", len(out))
