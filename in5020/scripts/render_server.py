#!/usr/bin/env python3
"""Render every diagrams/**/*.excalidraw scene to SVG with Excalidraw's own exporter.

  python3 scripts/render_server.py         then open http://127.0.0.1:8768/scripts/render.html

The page loads @excalidraw/utils, exports each scene and posts the SVGs back here;
this server writes them next to their .excalidraw files. Only listens on localhost.
"""
import http.server, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIAGRAMS = ROOT / "diagrams"


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)

    def do_GET(self):
        if self.path == "/scenes.json":  # every scene, keyed by its path relative to diagrams/
            scenes = {str(p.relative_to(DIAGRAMS).with_suffix("")): json.loads(p.read_text())["elements"]
                      for p in sorted(DIAGRAMS.rglob("*.excalidraw"))}
            body = json.dumps(scenes).encode()
            self.send_response(200); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()

    def do_POST(self):
        if self.path != "/save": self.send_error(404); return
        n = int(self.headers.get("Content-Length", 0))
        svgs = json.loads(self.rfile.read(n))
        written = 0
        for rel, svg in svgs.items():
            target = (DIAGRAMS / rel).with_suffix(".svg").resolve()
            if DIAGRAMS.resolve() not in target.parents or not svg.startswith("<svg"): continue
            target.write_text(svg); written += 1
        self.send_response(200); self.end_headers(); self.wfile.write(f"wrote {written} svgs".encode())
        print(f"wrote {written} SVGs to diagrams/")


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8768
    print(f"open http://127.0.0.1:{port}/scripts/render.html")
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
