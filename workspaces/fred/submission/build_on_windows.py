"""Runs workspaces/yoel/public/build.py on Windows, without changing it: py workspaces/fred/submission/build_on_windows.py OUT [--offline] [--branch]

build.py asks git for a path with backslashes on Windows, and git only knows forward slashes, so it stops with exit status 128.
This hands build.py a git() that turns the slashes round. Everything else is build.py itself. On Mac and Linux use build.py directly.
"""
import importlib.util, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("build", HERE.parents[2] / "yoel" / "public" / "build.py")
build = importlib.util.module_from_spec(spec); spec.loader.exec_module(build)


def git(*args):
    args = [a.replace("\\", "/") if isinstance(a, str) and a.startswith("HEAD:") else a for a in args]
    return subprocess.run(["git", *args], cwd=build.REPO, capture_output=True, check=True).stdout


build.git = git
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    build.main()
