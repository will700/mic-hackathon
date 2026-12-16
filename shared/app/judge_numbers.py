"""Brings in a new version of Will's judge: uv run shared/app/judge_numbers.py

It shows what changed in his code since we last took it, and puts his numbers into mask_inbox/judge/numbers.json. A change of code is
brought over by hand, into the file named below. Then "uv run shared/app/test_app.py team" says if ours gives the same results."""
import json, pathlib, subprocess

HERE = pathlib.Path(__file__).resolve().parent
WILL, OURS = HERE.parents[1] / "workspaces/will", HERE / "mask_inbox/judge/numbers.json"

CODE = {"overnight/techniques.py": "checks.py", "overnight/judge/overnight_judge.py": "__init__.py", "dayrun/reference/reference_check.py": "models.py", "dayrun/reference/judge_with_reference.py": "__init__.py"}


def numbers():
    read = lambda f: json.loads((WILL / f).read_text())
    one, flat, deep = read("overnight/judge/params.json"), read("overnight/judge/params_lamella.json"), read("dayrun/reference/calibration_loop.json")
    pick = lambda d, *keys: {k: d[k] for k in keys}
    return {"from": [one["version"], flat["version"]],
            "lamella": pick(flat, "iso_x", "iso_y", "accept_from", "reject_below"),
            "volumes": {o: {**pick(c, "x", "y", "dice_cuts"), "several": pick(c["several"], "x", "y", "accept_floor")} for o, c in deep.items()},
            "one_mask": {o: pick(c["zero"], "checks", "sign", "centre", "scale", "two_sided") for o, c in one["objects"].items()}}


if __name__ == "__main__":
    git = lambda *a: subprocess.run(["git", *a], cwd=WILL, capture_output=True, text=True, check=True).stdout.strip()
    last, now = json.loads(OURS.read_text())["commit"], git("log", "-1", "--format=%h", "--", *CODE, "overnight/judge", "dayrun/reference")
    for theirs, ours in CODE.items():
        if changed := git("diff", last, now, "--", theirs):
            print(f"\n=== changed since {last}: bring this into mask_inbox/judge/{ours}\n{changed}")
    OURS.write_text(json.dumps({"commit": now, **numbers()}, indent=1) + "\n")
    print(f"\nThe numbers are those of {now}. Now check: uv run shared/app/test_app.py team")
