"""Gives the tool another name, everywhere at once: python3 shared/app/rename.py grounded "Grounded"

First the command (small letters, no spaces), then the name as people read it. It changes the files of the app and of its checks on GitHub, the names of files that hold the name, and
in AGENTS.md and workspaces/yoel only the switch NAME_DEV. Notes, the ledger and the workspaces of others keep the old name. Then read the git diff, and run the checks that README.md names."""
import pathlib, re, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]


def main(new, shown):
    assert re.fullmatch(r"[a-z][a-z0-9]{2,}", new) and shown.strip() == shown != "", "the command: small letters and digits only. Then the name for people, in quotes"
    old, old_shown = re.search(r'^NAME, SHOWN = "(\w+)", "([^"]+)"', (REPO / "shared/app/mask_inbox/__init__.py").read_text(encoding="utf-8"), re.M).groups()
    git = lambda *a: subprocess.run(["git", *a], cwd=REPO, capture_output=True, text=True, check=True).stdout.splitlines()
    word = lambda x: rf"(?<![A-Za-z]){re.escape(x)}(?![A-Za-z])"
    ours = [(word(old_shown), shown), (word(old), new), (word(old.upper()), new.upper())]; n = 0
    for some, what in ((git("ls-files", "shared/app", ".github"), ours), (git("ls-files", "AGENTS.md", "workspaces/yoel/*.py", "workspaces/yoel/*.sh", ":!workspaces/yoel/public"), [(rf"\b{old.upper()}_DEV\b", f"{new.upper()}_DEV")])):
        for f in (REPO / x for x in some):
            if f == pathlib.Path(__file__).resolve() or f.is_symlink() or not f.is_file():
                continue
            try:
                text = f.read_bytes().decode()
            except UnicodeDecodeError:
                continue  # a picture or a font
            now = text
            for a, b in what: now = re.sub(a, lambda _: b, now)
            if now != text:
                f.write_bytes(now.encode()); n += 1
            if what is ours and old in f.name:
                git("mv", str(f), str(f.with_name(f.name.replace(old, new))))
    print(f"{old_shown} ({old}) is now {shown} ({new}), in {n} files.")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
