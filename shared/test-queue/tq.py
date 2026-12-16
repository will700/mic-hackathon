#!/usr/bin/env python3
"""The team's test queue: one file per test in open/, most important first.

    python3 shared/test-queue/tq.py                       the queue, in order
    python3 shared/test-queue/tq.py show ID               one item in full
    python3 shared/test-queue/tq.py add "Question?" -i 2 --who Fred --why "..." --how "..."
    python3 shared/test-queue/tq.py take ID Fred          say you are on it
    python3 shared/test-queue/tq.py release ID            give it back
    python3 shared/test-queue/tq.py rank ID 1             change its importance
    python3 shared/test-queue/tq.py done ID "what we found" --note docs/notes/....md
    python3 shared/test-queue/tq.py drop ID "why not"
    python3 shared/test-queue/tq.py done-list             finished and dropped items

ID is the file name without the number, or any part of it that fits one item.
Plain Python, no packages. Commit and push after any change: the queue is only shared once it is on main.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OPEN, DONE = HERE / "open", HERE / "done"
LEVELS = {1: "could change what we hand in", 2: "could change what we say", 3: "good to know"}
FIELDS = ["Added", "Why it matters", "How", "Time", "Needs", "Owner", "Source"]
NOBODY = "nobody yet"


def slugify(text):
    words = re.sub(r"[^a-z0-9]+", " ", text.lower()).split()
    return "-".join(words[:8])[:60].strip("-") or "item"


def read(path):
    text = path.read_text()
    item = {"path": path, "id": re.sub(r"^\d-", "", path.stem), "text": text}
    m = re.match(r"(\d)-", path.name)
    item["importance"] = int(m.group(1)) if m else 3
    m = re.search(r"^# (.+)$", text, re.M)
    item["title"] = m.group(1).strip() if m else item["id"]
    for key, value in re.findall(r"^- \*\*([^:*]+):\*\* *(.*)$", text, re.M):
        item[key.strip().lower()] = value.strip()
    return item


def items(folder):
    return [read(p) for p in sorted(folder.glob("*.md"))]


def find(key):
    found = [i for i in items(OPEN) if i["id"] == key] or [i for i in items(OPEN) if key in i["path"].stem]
    if len(found) != 1:
        names = ", ".join(i["id"] for i in found) or "nothing"
        sys.exit(f"'{key}' fits {names}. Run tq.py with no arguments to see the IDs.")
    return found[0]


def set_field(item, key, value):
    line = f"- **{key}:** {value}"
    pattern = rf"^- \*\*{re.escape(key)}:\*\*.*$"
    text = item["text"]
    text = re.sub(pattern, lambda _: line, text, count=1, flags=re.M) if re.search(pattern, text, re.M) \
        else text.rstrip("\n") + "\n" + line + "\n"
    item["text"] = text
    item["path"].write_text(text)


def today():
    return datetime.date.today().isoformat()


def cmd_list(_):
    queue = items(OPEN)
    if not queue:
        print("The queue is empty.")
        return
    level = None
    for n, i in enumerate(queue, 1):
        if i["importance"] != level:
            level = i["importance"]
            print(f"\n{level}. {LEVELS.get(level, '').upper()}")
        owner = i.get("owner", NOBODY)
        tag = "free" if owner == NOBODY else f"taken: {owner}"
        print(f"  {n:>2}. {i['title']}")
        print(f"      {i['id']}  |  {tag}  |  {i.get('time', '?')}  |  needs: {i.get('needs', 'nothing')}")
    print("\nFull item: tq.py show ID.  Take one: tq.py take ID <name>.  Then commit and push.")


def cmd_show(a):
    print(find(a.id)["text"])


def cmd_add(a):
    OPEN.mkdir(exist_ok=True)
    slug = slugify(a.slug or a.title)
    for folder in (OPEN, DONE):
        if any(i["id"] == slug for i in items(folder)):
            sys.exit(f"'{slug}' is already in {folder.name}/. Improve that item, or pass --slug.")
    path = OPEN / f"{a.importance}-{slug}.md"
    values = {"Added": f"{today()}, {a.who}", "Why it matters": a.why, "How": a.how, "Time": a.time,
              "Needs": a.needs, "Owner": a.owner or NOBODY, "Source": a.source}
    path.write_text(f"# {a.title}\n\n" + "".join(f"- **{k}:** {values[k]}\n" for k in FIELDS))
    print(f"Added {path.relative_to(HERE.parent.parent)}. Commit and push it.")


def cmd_take(a):
    item = find(a.id)
    owner = item.get("owner", NOBODY)
    if owner != NOBODY and owner.split(",")[0] != a.name and not a.force:
        sys.exit(f"{owner.split(',')[0]} already has '{item['id']}'. Ask them, or pass --force if they agreed.")
    set_field(item, "Owner", f"{a.name}, since {today()}")
    print(f"{a.name} now has '{item['id']}'. Commit and push so nobody else starts it.")


def cmd_release(a):
    item = find(a.id)
    set_field(item, "Owner", NOBODY)
    print(f"'{item['id']}' is free again. Commit and push.")


def cmd_rank(a):
    item = find(a.id)
    new = OPEN / f"{a.importance}-{item['id']}.md"
    item["path"].rename(new)
    print(f"'{item['id']}' is now importance {a.importance} ({LEVELS[a.importance]}). Commit and push.")


def close(a, word):
    item = find(a.id)
    set_field(item, word, f"{today()}. {a.text}" + (f" Details: `{a.note}`" if getattr(a, "note", None) else ""))
    DONE.mkdir(exist_ok=True)
    item["path"].rename(DONE / f"{item['id']}.md")
    print(f"Moved '{item['id']}' to done/. Commit and push.")


def cmd_done_list(_):
    for i in items(DONE):
        result = i.get("result") or ("dropped: " + i.get("dropped", ""))
        print(f"  {i['title']}\n      {result}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="cmd")
    s.add_parser("list")
    s.add_parser("done-list")
    x = s.add_parser("show"); x.add_argument("id")
    x = s.add_parser("add")
    x.add_argument("title", help="the question the test answers")
    x.add_argument("-i", "--importance", type=int, choices=[1, 2, 3], required=True,
                   help="1 could change what we hand in, 2 could change what we say, 3 good to know")
    x.add_argument("--who", required=True, help="who is adding it")
    x.add_argument("--why", required=True, help="what changes if the answer is yes, and if it is no")
    x.add_argument("--how", required=True, help="data, script and what number to report")
    x.add_argument("--time", default="?", help="rough time, e.g. '30 min'")
    x.add_argument("--needs", default="nothing", help="GPU, a person's eyes, a teammate's yes, ...")
    x.add_argument("--source", default="none", help="the note or paper it comes from")
    x.add_argument("--owner", default=None, help="if someone already has it")
    x.add_argument("--slug", default=None, help="short ID, if the one made from the title is poor")
    x = s.add_parser("take"); x.add_argument("id"); x.add_argument("name"); x.add_argument("--force", action="store_true")
    x = s.add_parser("release"); x.add_argument("id")
    x = s.add_parser("rank"); x.add_argument("id"); x.add_argument("importance", type=int, choices=[1, 2, 3])
    x = s.add_parser("done"); x.add_argument("id"); x.add_argument("text", help="the result in one line")
    x.add_argument("--note", help="where the numbers live")
    x = s.add_parser("drop"); x.add_argument("id"); x.add_argument("text", help="why it is not worth running")
    a = p.parse_args()
    {"list": cmd_list, None: cmd_list, "show": cmd_show, "add": cmd_add, "take": cmd_take, "release": cmd_release,
     "rank": cmd_rank, "done": lambda a: close(a, "Result"), "drop": lambda a: close(a, "Dropped"),
     "done-list": cmd_done_list}[a.cmd](a)


if __name__ == "__main__":
    main()
