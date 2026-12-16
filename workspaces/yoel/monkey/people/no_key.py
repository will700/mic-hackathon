# Tries to get in at the second address without the key, with an old key, and with a key but for more than it allows.
import http.client, socket, threading, io
def raw(port, text, wait=3):
    s = socket.create_connection(("127.0.0.1", port), timeout=wait); s.sendall(text if isinstance(text, bytes) else text.encode("latin-1")); out = b""
    try:
        while x := s.recv(65536): out += x
    except OSError: pass
    s.close(); return out
def call(port, method, path, body=None, **h):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=20); c.request(method, path, body, {k.replace("_", "-"): v for k, v in h.items()}); r = c.getresponse(); return r.status, r.read()[:300]
def upload(name, tif, source="model_1", image="image"):
    b = "XX"; part = lambda n, f, d: f'--{b}\r\nContent-Disposition: form-data; name="{n}"{f}\r\n\r\n'.encode() + d + b"\r\n"
    return part("case", "", name.encode()) + part(image, '; filename="a.tif"', tif) + part(source, '; filename="a.tif"', tif2) + f"--{b}--\r\n".encode(), {"Content-Type": f"multipart/form-data; boundary={b}"}
tif, tif2 = (w / "data/images/img_0169.tif").read_bytes(), (w / "data/masks/model_1/img_0169.tif").read_bytes()
(w / "lab").mkdir(); t.p.kill(); t.p.wait(); t.on = "run"; shutil.move(w / "data", w / "seed"); (w / "data/images").mkdir(parents=True); (w / "data/masks/m").mkdir(parents=True); shutil.copy(w / "seed/images/img_0022.tif", w / "data/images"); shutil.copy(w / "seed/masks/model_1/img_0022.tif", w / "data/masks/m"); t.start(); wait()
print(ask("connect", {"folder": str(w / "lab"), "object": "lamella"})); x = ask("let-in", {"where": "else"}); key = x["key"]; P = ask("lab")["outside"]["port"]; good = {"Authorization": f"Bearer {key}"}; print("with the key:", call(P, "GET", "/cases", **good))
start = key[:8]; tries = {"nothing": {}, "empty Bearer": {"Authorization": "Bearer "}, "Bearer only": {"Authorization": "Bearer"}, "the start the page shows": {"Authorization": f"Bearer {start}"}, "Basic": {"Authorization": "Basic " + key}, "another case": {"Authorization": f"Bearer {key.upper()}"}, "cookie": {"Cookie": f"key={key}"}, "X-Forwarded-For me": {"X_Forwarded_For": "127.0.0.1"}, "Host of the page": {"Host": "127.0.0.1:8367", "Origin": "http://127.0.0.1:8367"}, "the hash": {"Authorization": "Bearer " + __import__("hashlib").sha256(key.encode()).hexdigest()}}
for name, h in tries.items():
    time.sleep(1.05); got = [call(P, m, p, **h)[0] for m, p in (("GET", "/cases"),)]; print(f"  {name:26}", got, "IN!" if got[0] < 400 else "")
time.sleep(1.05); print("  key in the address", call(P, "GET", f"/cases?key={key}")[0]); 
print("other ways of asking:", {m: call(P, m, "/cases")[0] for m in ("HEAD", "PUT", "DELETE", "OPTIONS", "PATCH", "TRACE")})
for name, msg in {"two keys, good one second": f"GET /cases HTTP/1.1\r\nHost: x\r\nAuthorization: Bearer no\r\nAuthorization: Bearer {key}\r\nConnection: close\r\n\r\n", "http 0.9": "GET /cases\r\n\r\n", "rubbish": "\x00\x01\x02\r\n\r\n", "huge header": "GET /cases HTTP/1.1\r\nX: " + "a" * 70000 + "\r\n\r\n", "second call hidden in the first": "POST /cases HTTP/1.1\r\nHost: x\r\nContent-Length: 4\r\n\r\nabcdGET /api/state HTTP/1.1\r\nHost: 127.0.0.1:8367\r\n\r\n"}.items(): time.sleep(1.05); print(f"  {name:32}", raw(P, msg)[:60].split(b"\r\n")[0])
time.sleep(1.05); print("with the key, for more than cases:", {p: call(P, "GET", p, **good)[0] for p in ("/", "/api/state", "/api/lab", "/results/decisions.csv", "/cases/../api/state", "/cases/%2e%2e/api/state", "/cases/..%2f..%2frun.json", "/docs/", "/sample/api/state", "//api/state", "/decisions")}, "POST /api/new-key", call(P, "POST", "/api/new-key", "{}", Content_Type="application/json", **good)[0])
print("names that should not get far:")
for n in ("../../evil", "/etc/evil", "..", "a/b", "a\\b", "x" * 400, "<img src=x onerror=alert(1)>", "nul\x00l", "CON", ".hidden", "ok name é 🧫", "", "'; rm -rf", "a\r\nX: y"):
    body, h = upload(n, tif); c, r = call(P, "POST", "/cases", body, **h, **good); print(f"  {n[:30]!r:34}", c, r[:130].decode(errors="replace"))
for src in ("../x", "images", "masks", "results", "a/b", "__proto__", "<b>m"): body, h = upload("src test", tif, src); print("   mask name", repr(src), *call(P, "POST", "/cases", body, **h, **good)[:1])
print("outside the folder:", [str(p.relative_to(w)) for p in w.iterdir() if p.name not in ("data", "seed", "lab", "bin", "empty", "photos", "config", "server.log", "turn")]); print("in images:", sorted(p.name[:40] for p in (w / "lab/images").iterdir()))
log = ask("lab")["outside"]["knocks"]; print("the page says:", [(k["from"], k["what"], k["why"] and k["why"][:60]) for k in log][:4]); print("key anywhere on disk:", [str(p) for p in w.rglob("*") if p.is_file() and key.encode() in p.read_bytes()])
new = ask("new-key", {})["key"]
print("old key now", call(P, "GET", "/cases", **good)[0]); time.sleep(1.05); print("new key", call(P, "GET", "/cases", Authorization=f"Bearer {new}")[0])
print("guessing from one computer, 300 tries in parallel:"); n = {}
def guess():
    for _ in range(30): c = call(P, "GET", "/cases", Authorization="Bearer x")[0]; n[c] = n.get(c, 0) + 1
qs = [threading.Thread(target=guess) for _ in range(10)]; b = time.time(); [q.start() for q in qs]; [q.join() for q in qs]; print("  ", n, f"{time.time() - b:.1f} s")
time.sleep(1.1); socks = [socket.create_connection(("127.0.0.1", P)) for _ in range(60)]; b = time.time()
try: r = call(P, "GET", "/cases", Authorization=f"Bearer {new}")[0]
except Exception as e: r = repr(e)
print("60 lines opened by somebody without a key, saying nothing. The lab's own call:", r, f"after {time.time() - b:.1f} s"); [s.close() for s in socks]
print(ask("keep-out", {})); time.sleep(.5)
try: print("after turning it off:", call(P, "GET", "/cases", Authorization=f"Bearer {new}"))
except OSError as e: print("after turning it off:", repr(e))
