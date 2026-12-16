# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["playwright", "pillow"]
# ///
"""Opens the sample in the Chrome or Edge that is on this computer, and uses it: uv run shared/app/test_browser.py [msedge] [folder for pictures]

Only for what test_app.py cannot see: does the page draw, does it answer a click. Our automatic checks on Windows and Linux run it."""
import pathlib, subprocess, sys
from playwright.sync_api import sync_playwright

channel, out = (sys.argv[1:] + ["chrome", "shots"][len(sys.argv) - 1:])[:2]
pathlib.Path(out).mkdir(parents=True, exist_ok=True)
tool = subprocess.Popen(["uvx", "--from", str(pathlib.Path(__file__).parent), "maskcheck", "demo", "--no-browser", "--port", "0"], stdout=subprocess.PIPE, encoding="utf-8")
try:
    address = next(line for line in tool.stdout if "open at" in line).split()[-1]
    with sync_playwright() as p:
        page, odd = (b := p.chromium.launch(channel=channel)).new_page(viewport={"width": 1280, "height": 800}), []
        page.on("pageerror", lambda e: odd.append(str(e))); page.on("console", lambda m: m.type == "error" and odd.append(m.text))
        state = lambda: page.request.get(address + "api/state").json()
        page.goto(address)
        for _ in range(300):
            if state()["run"]["status"] == "finished" and (seen := page.evaluate("document.images.length && [...document.images].every((i) => i.naturalWidth)")):
                break
            page.wait_for_timeout(300)
        assert seen, "the inbox shows no pictures"
        page.wait_for_timeout(1500); page.screenshot(path=f"{out}/inbox.png")
        page.locator(".btn.main:visible").first.click(); page.wait_for_timeout(1500); page.screenshot(path=f"{out}/question.png")
        page.keyboard.press("u"); page.wait_for_timeout(1000); page.screenshot(path=f"{out}/answered.png")
        said = [says for c in state()["cases"] for says in c["said"].get("flags", {}).values()]
        # the other screens: nothing lies over their buttons (trial: would this click arrive?)
        page.goto(address.replace("sample/", "")); page.locator("#choose").click(trial=True, timeout=5000); page.locator("#try").click(trial=True, timeout=5000); page.screenshot(path=f"{out}/start.png")
        page.goto(address.replace("sample/", "#/connect")); page.locator("[data-place=network]").click(timeout=5000); page.locator("#turn-on .main").click(trial=True, timeout=5000); page.screenshot(path=f"{out}/connect.png")
        page.goto(address.replace("sample/", "docs/")); page.wait_for_selector("#page h1"); page.screenshot(path=f"{out}/docs.png")
        assert said == ["unsure"] and not odd, (said, odd)
        print("ok ", channel, b.version); b.close()
finally:
    tool.terminate()
