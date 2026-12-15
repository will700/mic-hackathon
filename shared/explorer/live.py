"""Like serve.py, but the open page reloads itself whenever a file in explorer/ changes. For working on the views.

    python3 live.py [port]      (default 8019)

Reads every file from disk on each request (no caching), and /data/ from data/_web. Writes nothing. Each page polls /__changed and reloads itself when a watched file changes."""
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from common import WEB as DATA  # data/_web, or wherever MIC18_DATA points

HERE = Path(__file__).resolve().parent
WEB = HERE / "web"
WATCH = [HERE]  # code only; data/_web is large and changes only when a prep script runs

RELOAD = b"""<script>
(() => { let v = null;
  setInterval(async () => {
    try { const r = await (await fetch('/__changed', { cache: 'no-store' })).text();
      if (v && r !== v) location.reload(); v = r; } catch {}
  }, 1000);
})();
</script>"""


def stamp():
    """Latest modification time across the watched code."""
    t = 0.0
    for d in WATCH:
        for dirpath, _, files in os.walk(d):
            for f in files:
                try:
                    t = max(t, os.stat(os.path.join(dirpath, f)).st_mtime)
                except OSError:
                    pass
    return t


class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_bytes(self, body, kind):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0].split("#")[0]
        if path == "/__changed":
            return self.send_bytes(str(stamp()).encode(), "text/plain")
        if path in ("/", "/index.html"):
            html = (WEB / "index.html").read_bytes().replace(b"</body>", RELOAD + b"</body>")
            return self.send_bytes(html, "text/html; charset=utf-8")
        return super().do_GET()

    def translate_path(self, path):
        path = path.split("?")[0].split("#")[0]
        if path.startswith("/data/"):
            from urllib.parse import unquote
            p = (DATA / unquote(path[len("/data/"):])).resolve()
            return str(p) if p.is_relative_to(DATA.resolve()) else str(DATA / "__nope__")  # no escaping data/_web
        return super().translate_path(path)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8019
    print(f"1.8 explorer, reloads on every edit: http://localhost:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), partial(Handler, directory=str(WEB))).serve_forever()
