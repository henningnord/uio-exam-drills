# Dev server for rendering Excalidraw diagrams: serves the project folder and
# accepts POST /save?name=<file> to write rendered output into build/.
import http.server, os, sys, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def do_POST(s):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(s.path).query)
        name = os.path.basename(q.get('name', ['out.json'])[0])
        data = s.rfile.read(int(s.headers['Content-Length']))
        with open(os.path.join(ROOT, 'build', name), 'wb') as f: f.write(data)
        s.send_response(200); s.end_headers(); s.wfile.write(b'ok')
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1]) if len(sys.argv) > 1 else 8765), H).serve_forever()
