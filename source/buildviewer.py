import base64, sys
base = "https://cdn.jsdelivr.net/npm/three@0.160.0/"
t = open("viewer.tpl.html").read()
t = t.replace("{{SCENE}}", open("scene.json").read()).replace("{{IMG}}", base64.b64encode(open("elev.jpg", "rb").read()).decode()).replace("{{THREE}}", base)
open("viewer.html", "w").write(t); print("viewer.html", len(t))
