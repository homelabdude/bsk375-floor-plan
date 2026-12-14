DUPLEX 3D MODEL - 30'x40' east-facing G+2
==========================================

OPEN THIS
  Duplex 3D viewer.html   Double-click it. It opens in Safari or Chrome and works
                          offline: three.js, the model and your render are all inside
                          this one file.
  Duplex drawings.pdf     8 A3 sheets (site plan, 4 floor plans, front elevation,
                          stair section, notes). Print at "Actual size" for a true 1:50.
  Fit check.html          The agreed 2D layout (v3) with the room-by-room table.

VIEWER TIPS
  Drag to orbit, scroll or pinch to zoom, right-drag to pan.
  Measure: click Measure, then click two points. Points snap to wall faces and corners.
  Plan views measure flat at floor level. Readings are in ft-in and mm.
  Iso buttons: dollhouse view of one floor (walls cut at 6 ft). Drag to spin it.
  Right-hand panel: click a number on your render to fly to the same spot in 3D.

DATA (for anyone rebuilding or importing it)
  data/model.json   The single source of truth. Units are feet. x runs across the plot
                    (left to right, facing the house from the road), y runs front to
                    back (0 = front face of the building), z is height.
                    Setbacks, wall thicknesses, levels and every room rectangle.
  data/scene.json   The 3D geometry generated from model.json: about 450 boxes, each
                    [x0, x1, y0, y1, z0, z1, material, floor].

SOURCE (Python 3, to regenerate after a change)
  1. Edit source/model.py (room rectangles, setbacks, heights), then run:
        python3 model.py        -> model.json (with fit checks)
        python3 render.py       -> Fit check page
        python3 build3d.py      -> scene.json (3D geometry)
        python3 buildviewer.py  -> viewer.html (loads three.js from the web)
        python3 drawings.py     -> drawings.html (print to PDF on A3)
  elev.jpg is the front elevation crop from your original render.

Concept design for discussion. Not for construction or approval.
