# "Another object" with names that mean something to a page, a table or a person, and a change of name or numbers after a decision.
import itertools
keep = {"img_0022", "img_0169", "img_0147"}
for p in [*(w / "data/images").iterdir(), *(w / "data/masks").glob("*/*")]:
    if p.stem not in keep: p.unlink()
shutil.rmtree(w / "data/results", ignore_errors=True)
def new(name, numbers=None, results=None): return ask("open", {"folder": str(w / "data"), "object": f"other:{name}", "results": str(results or w / f"r{next(n)}"), **({"numbers": numbers} if numbers is not None else {})})
n = itertools.count()
for name in ("<img src=x onerror=alert(1)>", "<b>", "a&b", '"', "'; drop", "`${1}`", "", "   ", "x" * 41, "W" * 40, "a‮b", "a\nb", "Nucleus 🧫", "+SUM(A1)", "@x", "constructor", "__proto__", "Background", "background", "Not sure", "0", "a:b", "../x"):
    r = new(name); print(f"{name[:24]!r:28}", r.get("error", "ok")[:110], "" if "error" in r else (wait()[0], st()["cases"][0]["classes"], [c.get("why", "")[:60] for c in st()["cases"] if c["status"] == "failed"][:1]))
print("## numbers")
for x in ({"1": "Wall", "2": "Nucleus"}, {"1": "constructor", "2": "toString"}, {"1": "Background", "2": "background"}, {"1": "Not sure"}, {"99999": "x"}, {"-1": "x"}, {"1": "a", "2": "A"}, {str(i): f"c{i}" for i in range(1, 10)}, {"1": None}, {"1": ["x"]}, [], "1=a", {"1": "x" * 50}):
    r = new("Cell", x); print(f"{str(x)[:46]:48}", str(r.get("error", "ok"))[:130], "" if "error" in r else (wait()[0], st()["cases"][0]["classes"]))
print("## a name or a number changed after a decision"); r = w / "one"
print(new("Cell", {"1": "Wall", "2": "Nucleus", "3": "Hole", "4": "Gap"}, r), wait()); id = "img_0022"; c = case(id); print(c["classes"], accept(id, 2), row(id, r)["outcome"], row(id, r)["decided_by"])
for name, x, what in (("Cell", None, "again, nothing said"), ("Kern", {"1": "Wall", "2": "Nucleus", "3": "Hole", "4": "Gap"}, "another name for the object"), ("Cell", {"1": "Nucleus", "2": "Wall", "3": "Hole", "4": "Gap"}, "1 and 2 swapped"), ("Cell", {"1": "Wall", "2": "Nucleus", "3": "Hole", "4": "Gap"}, "as at first")):
    q = new(name, x, r); print(f"{what:28}", q, wait() if "ok" in q else "", {k: row(id, r)[k] for k in ("outcome", "decided_by", "mask")}, "approved file there:", (r / f"approved/{id}.tif").exists(), case(id)["said"].get("held"))
print(ask("open", {"folder": str(w / "data"), "object": "lamella", "results": str(r)}))
