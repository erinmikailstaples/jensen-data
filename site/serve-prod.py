"""Local stand-in for the production nginx: serves only the files the Dockerfile ships,
with the same security headers, cache rules, /healthz and custom 404."""
import http.server, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
SHIPPED = {"index.html", "methods.html", "404.html", "styles.css", "app.js", "robots.txt", "sitemap.xml"}
HEADERS = re.findall(r'add_header (\S+) "(.*)" always;', (ROOT / "security-headers.conf").read_text())

def cache_for(path):
    if path.endswith(".html") or path == "/": return "public, max-age=0, must-revalidate"
    if re.search(r"\.(css|js|csv|json|xml|txt)$", path): return "public, max-age=3600, stale-while-revalidate=86400"
    if re.search(r"\.(svg|png|ico)$", path): return "public, max-age=604800"

class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".csv": "text/csv", ".svg": "image/svg+xml"}
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def end_headers(self):
        for k, v in HEADERS: self.send_header(k, v)
        c = cache_for(self.path.split("?")[0])
        if c: self.send_header("Cache-Control", c)
        super().end_headers()
    def shipped(self, p):
        p = p.split("?")[0].split("#")[0].lstrip("/") or "index.html"
        return p in SHIPPED or re.match(r"^(assets|data)/[\w.-]+$", p)
    def do_GET(self):
        if self.path == "/healthz":
            self.send_response(200); self.send_header("Content-Type", "text/plain"); self.end_headers(); self.wfile.write(b"ok\n"); return
        if not self.shipped(self.path) or not (ROOT / (self.path.split("?")[0].lstrip("/") or "index.html")).is_file():
            body = (ROOT / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        super().do_GET()
    def log_message(self, *a): pass

http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 4173), H).serve_forever()
