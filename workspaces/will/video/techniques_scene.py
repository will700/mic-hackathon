"""The search behind the judge, in pictures (Manim), for Fred's line "we went through forty published techniques, ran over two hundred experiments,
and kept three questions" (the judge has no three scores: one rule per object, see clips.py judge_tree). Real data: the 40 techniques of shared/explorer/web/techniques.json (one paper each, coloured by family), the 219 entries of
the team's experiment log shared/explorer/web/results/experiments.json (each a dot at the time it was logged),
then all of them gather into the one judge (Grounded's logo). The log's 'kept' and 'dropped' are not shown: 'dropped' also holds runs that only
crashed, and 'kept' holds checks, so neither means 'went into the judge'. Words: only the counts.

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
        rng = np.random.default_rng(7)
        pts = []
        for x in E:
            h = (dt.datetime.fromisoformat(f"{x['date']}T{x['time']}") - t0).total_seconds() / 3600
            s = "entry"; y = rng.uniform(-2.2, 1.6)  # height means nothing: every entry alike
            pts.append((np.clip(h / span, 0, 1) * 12.4 - 6.2, y, s))
        dots = VGroup(*[Dot(papers[k % 40].get_center(), radius=.065, color=SUB_) for k in range(len(pts))])
        days = VGroup(*[Text(d_, font=F, color=SUB_, font_size=24).move_to([(24 * k + 5) / span * 12.4 - 6.2, -3.45, 0]) for k, d_ in enumerate(("15 Dec", "16 Dec", "17 Dec"))])  # midday of each day
        c219 = count(219, "experiments")
        self.play(FadeOut(papers, scale=.6), FadeIn(dots), ReplacementTransform(c40, c219), run_time=.9)
        self.play(LaggedStart(*[d.animate.move_to([x, y, 0]) for d, (x, y, s) in zip(dots, pts)], lag_ratio=.006), FadeIn(days), run_time=2.6)
        # all of it is what the judge stands on: the dots gather into it
        self.play(*[d.animate.set_color(BLUE_) for d in dots], run_time=.6); self.wait(.6)
        logo = SVGMobject(f"{REPO}/shared/app/mask_inbox/web/logo.svg").set(height=1.6).shift(DOWN * .2)
        cj = count("1", "judge, no neural network", BLUE_)
        self.play(*[d.animate.move_to(logo.get_center()).set_opacity(0) for d in dots], FadeOut(days), ReplacementTransform(c219, cj), run_time=1.4)
        self.play(FadeIn(logo, scale=.8), run_time=.8)
        self.wait(1.6)
