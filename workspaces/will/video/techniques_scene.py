"""The search behind the judge, in pictures (Manim), for Fred's line "we went through forty published techniques, ran over two hundred experiments,
and kept three questions". Real data: the 40 techniques of shared/explorer/web/techniques.json (one paper each, coloured by family), the 219 entries of
the team's experiment log shared/explorer/web/results/experiments.json (each a dot at the time it was logged: kept blue, dropped amber, notes grey),
then the dropped ones fall away and the kept ones flow into the three questions, shown as pictures (from manim_assets.py).
Words: only the three counts.

usage:  ~/anaconda3/envs/manim/bin/manim -qh --fps 30 techniques_scene.py Techniques
"""
import datetime as dt, json, os
import numpy as np
from manim import *

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f"{HERE}/../../..")
A = f"{REPO}/data/_work/video/manim_assets"; FONT_FILE = f"{REPO}/data/_work/video/clips/Inter.ttf"; F = "Inter Variable"
T = json.load(open(f"{REPO}/shared/explorer/web/techniques.json"))["techniques"]
E = json.load(open(f"{REPO}/shared/explorer/web/results/experiments.json"))["experiments"]
BLUE_, AMBER_, GREY_, INK_, SUB_ = "#1d5fe0", "#e68c14", "#c4c4c4", "#141414", "#707070"
FAM = ["#1d5fe0", "#2e9e4f", "#e82127", "#e68c14", "#28b8b0", "#8a5cd6", "#bf882c", "#5d7c38"]
config.background_color = WHITE


def paper(colour):
    page = RoundedRectangle(corner_radius=.05, width=.5, height=.66, stroke_color=colour, stroke_width=3, fill_color=WHITE, fill_opacity=1)
    lines = VGroup(*[Line(LEFT * .16, RIGHT * (.16 if k < 3 else .04), stroke_color=colour, stroke_width=2.5).shift(UP * (.18 - .11 * k)) for k in range(4)])
    return VGroup(page, lines.move_to(page))


def count(n, words, colour=INK_):
    big = Text(str(n), font=F, weight=BOLD, color=colour, font_size=96)
    small = Text(words, font=F, color=SUB_, font_size=32).next_to(big, RIGHT, .3, aligned_edge=DOWN).shift(UP * .12)
    return VGroup(big, small).to_edge(UP, buff=.5)


class Techniques(Scene):
    def construct(self):
        with register_font(FONT_FILE):
            self.run()

    def run(self):
        # 40 published techniques, one paper each, coloured by family
        fams = sorted({t["family"] for t in T}, key=lambda f: -sum(t["family"] == f for t in T))
        ts = sorted(T, key=lambda t: fams.index(t["family"]))
        papers = VGroup(*[paper(FAM[fams.index(t["family"])]) for t in ts]).arrange_in_grid(4, 10, buff=(.42, .32)).shift(DOWN * .3)
        c40 = count(40, "published techniques")
        self.play(FadeIn(c40), LaggedStart(*[FadeIn(p, shift=UP * .15) for p in papers], lag_ratio=.03), run_time=2.2)
        self.wait(.6)

        # 219 experiments over three days: each paper sends dots to the time line
        t0 = dt.datetime(2026, 12, 15, 7); span = 55.0
        lane = {"kept": .9, "dropped": -1.6}; rng = np.random.default_rng(7)
        pts = []
        for x in E:
            h = (dt.datetime.fromisoformat(f"{x['date']}T{x['time']}") - t0).total_seconds() / 3600
            s = x["status"] if x["status"] in lane else "info"
            y = lane.get(s, -.35) + rng.uniform(-.55, .55) - .3
            pts.append((np.clip(h / span, 0, 1) * 12.4 - 6.2, y, s))
        dots = VGroup(*[Dot(papers[k % 40].get_center(), radius=.065, color=SUB_) for k in range(len(pts))])
        days = VGroup(*[Text(d_, font=F, color=SUB_, font_size=24).move_to([(24 * k + 5) / span * 12.4 - 6.2, -3.45, 0]) for k, d_ in enumerate(("15 Dec", "16 Dec", "17 Dec"))])  # midday of each day
        c219 = count(219, "experiments")
        self.play(FadeOut(papers, scale=.6), FadeIn(dots), ReplacementTransform(c40, c219), run_time=.9)
        self.play(LaggedStart(*[d.animate.move_to([x, y, 0]) for d, (x, y, s) in zip(dots, pts)], lag_ratio=.006), FadeIn(days), run_time=2.6)
        col = {"kept": BLUE_, "dropped": AMBER_, "info": GREY_}
        self.play(*[d.animate.set_color(col[s]).scale(1.25 if s != "info" else .8) for d, (x, y, s) in zip(dots, pts)], run_time=.8)
        self.wait(.5)

        # the dropped ones fall away, the notes fade, the kept ones become three questions
        drop = [d for d, p in zip(dots, pts) if p[2] == "dropped"]; info = [d for d, p in zip(dots, pts) if p[2] == "info"]
        kept = [d for d, p in zip(dots, pts) if p[2] == "kept"]
        minus = Text(f"−{len(drop)}", font=F, weight=BOLD, color=AMBER_, font_size=60).move_to([5.6, -1.9, 0])
        self.play(*[d.animate.shift(DOWN * 3).set_opacity(0) for d in drop], *[d.animate.set_opacity(0) for d in info], FadeIn(minus), FadeOut(days), run_time=1.3)
        pics = Group(*[ImageMobject(f"{A}/{n}.png").set(height=2.3) for n in ("differ", "pieces", "vote")]).arrange(RIGHT, buff=.55).shift(DOWN * .4)
        frames = VGroup(*[SurroundingRectangle(p, color=BLUE_, buff=0, stroke_width=5, corner_radius=.06) for p in pics])
        c3 = count(3, "questions", BLUE_)
        self.play(*[d.animate.move_to(pics[k % 3].get_center()).set_opacity(0) for k, d in enumerate(kept)], FadeOut(minus), ReplacementTransform(c219, c3), run_time=1.4)
        nums = VGroup(*[VGroup(Circle(.3, color=BLUE_, fill_opacity=1, stroke_width=0), Text(str(k + 1), font=F, weight=BOLD, color=WHITE, font_size=30)).next_to(p, DOWN, .3) for k, p in enumerate(pics)])
        self.play(LaggedStart(*[FadeIn(Group(p, f), scale=.85) for p, f in zip(pics, frames)], lag_ratio=.2), FadeIn(nums), run_time=1.2)
        self.wait(1.6)
