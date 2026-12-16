DUPLEX 3D MODEL - 30'x40' east-facing G+2
==========================================

OPEN THIS
  Duplex 3D viewer.html   Double-click it. It opens in Safari or Chrome and works
                          offline: three.js, the model and your render are all inside
                          this one file.
  Floor plans.html        To-scale plans of every floor, how each floor works, decisions
                          so far, room-by-room sizes and the points still open.

VIEWER TIPS
  Drag to orbit, scroll or pinch to zoom (zooms towards the cursor), right-drag to pan.
  Walk inside: first-person at eye height. W A S D or arrow keys to move, drag to look,
              scroll to step, Shift to hurry. Ground / First / Second / Roof jump floors;
              Exit walk (or Esc) goes back to the isometric view of that floor.
              Walls and furniture stop you; doors open automatically.
  Measure: click Measure, then click two points. Points snap to wall faces and corners.
  Plan views measure flat at floor level; isometric and walk views measure true 3D points.
  Quality (in Controls): Auto picks High or Fast after timing the first second.
  Fast drops to 1x pixels, lighter shadows and no ambient occlusion in the walk;
  use it on older or slower laptops.
  Readings are in ft-in and mm.
  Isometric views: dollhouse view of one floor (walls cut at 6 ft). Drag to spin it.
  Open doors: swings every hinged door open (each in its real direction) and slides
              the lift doors; click again to close. Glass sliders are drawn shut.
  Right-hand panel: click a number on your render to fly to the same spot in 3D.

DATA (for anyone rebuilding or importing it)
  data/model.json   The single source of truth. Units are feet. x runs across the plot
                    (left to right, facing the house from the road), y runs front to
                    back (0 = front face of the building), z is height.
                    Setbacks, wall thicknesses, levels and every room rectangle.
  data/scene.json   The 3D geometry generated from model.json: about 1,400 boxes, each
                    [x0, x1, y0, y1, z0, z1, material, floor].

SOURCE (Python 3, to regenerate after a change)
  1. Edit source/model.py (room rectangles, setbacks, heights), then run:
        python3 model.py        -> model.json (with fit checks)
        python3 render.py       -> index.html (copy to "Floor plans.html")
        python3 build3d.py      -> scene.json (3D geometry)
        python3 buildviewer.py  -> viewer.html (loads three.js from the web)
  elev.jpg is the front elevation crop from your original render.

Concept design for discussion. Not for construction or approval.
