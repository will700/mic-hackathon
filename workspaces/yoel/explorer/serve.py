"""Serve the 1.8 explorer: python3 serve.py [port]  then open http://localhost:8018

Listens on every network interface so a phone on the same network can open it too; the address is printed at start.

/        the web app (this folder's web/)
/data/   the derived web cache (common.WEB), built by the scripts in prep/
"""
import socket
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from common import WEB

APP = Path(__file__).parent / "web"


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        clean = path.split("?", 1)[0].split("#", 1)[0]
        if clean.startswith("/data/"):
            # ponytail: SimpleHTTPRequestHandler already blocks ".." escapes relative to `directory`
            self.directory = str(WEB)
            return super().translate_path(clean[len("/data"):])
        self.directory = str(APP)
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8018
    print(f"1.8 explorer on http://localhost:{port}  (data cache: {WEB})")
    try:  # the address other devices on this network use; connecting a UDP socket sends nothing
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))
            print(f"from a phone on the same network: http://{probe.getsockname()[0]}:{port}")
    except OSError:
        print("no network address found; reachable from this machine only")
    ThreadingHTTPServer(("0.0.0.0", port), partial(Handler, directory=str(APP))).serve_forever()
