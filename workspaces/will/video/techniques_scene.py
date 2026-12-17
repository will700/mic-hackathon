"""The search behind the judge, in pictures (Manim), for Fred's line "we went through forty published techniques, ran over two hundred experiments,
and kept three questions" (the judge has no three scores: one rule per object, see clips.py judge_tree). Real data: the 40 techniques of
shared/explorer/web/techniques.json (one paper each, coloured by family), the 219 entries of the team's experiment log
shared/explorer/web/results/experiments.json (each a dot at the time it was logged, all alike: the log's 'kept' and 'dropped' are not shown, as
'dropped' also holds runs that only crashed and 'kept' holds checks), then the 40 in their 8 families (two we could not use: they need the model, or
two halves of the data), a bar for each thing we ran on the lamellae (corrected mask first, dev images), coloured by whether it is in judge v7 (dark green, "ours"),
was dropped (tan, "other") or left out though it worked (pale), how the vote that fails on lamellae works on vesicles, the recipe left for each kind of
object, and last the one judge (Grounded's logo). Numbers from experiments.json, each next to its line below.

usage:  ~/anaconda3/envs/manim/bin/manim -qh --fps 30 techniques_scene.py Techniques
"""
import datetime as dt, json, os
import numpy as np
from manim import *
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f"{HERE}/../../..")
A = f"{REPO}/data/_work/video/manim_assets"; FONT_FILE = f"{REPO}/data/_work/video/clips/Inter.ttf"; F = "Inter Variable"
T = json.load(open(f"{REPO}/shared/explorer/web/techniques.json"))["techniques"]
E = json.load(open(f"{REPO}/shared/explorer/web/results/experiments.json"))["experiments"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame_style import OURS as BLUE_, OTHER as AMBER_, INK as INK_, SOFT as SUB_, CATEGORIES as FAM, use_frame_motion
GREY_ = "#dcd7c9"  # shared/video/frame.md: in the judge = 'ours', dropped = 'other', left out = the border tone; families in the logo's bands
use_frame_motion()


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
        self.wait(.6)

        # the papers come back, grouped by family: what each family is, and which two we could not use with what we are given
        self.play(FadeOut(dots), FadeOut(days), FadeOut(c219), run_time=.6)
        cols = VGroup()
        for k, f in enumerate(fams):
            n = sum(t["family"] == f for t in T)
            stack = VGroup(*[paper(FAM[k]).scale(.62) for _ in range(n)]).arrange_in_grid(cols=2, buff=(.12, .1))
            name = VGroup(*[Text(w, font=F, color=INK_, font_size=21) for w in SHORT[f]]).arrange(DOWN, buff=.06)
            cols.add(VGroup(name, stack).arrange(DOWN, buff=.4))
        cols.arrange(RIGHT, buff=.45, aligned_edge=UP); cols.scale(min(1.35, 13 / cols.width)).move_to(UP * .4)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * .2) for c in cols], lag_ratio=.08), run_time=1.6)
        blocked = VGroup()
        for k, f in enumerate(fams):
            if f in BLOCKED:
                cols[k].generate_target(); cols[k].target.set_opacity(.25)
                blocked.add(Text(BLOCKED[f], font=F, color=SUB_, font_size=19, line_spacing=.8).next_to(cols[k], DOWN, .15))
        self.play(*[MoveToTarget(cols[k]) for k, f in enumerate(fams) if f in BLOCKED], FadeIn(blocked), run_time=.8)
        self.wait(1.0)

        # tested on the lamellae: how often each puts the corrected mask first (dev images; guessing 25%)
        chips = VGroup()
        self.play(FadeOut(blocked), FadeOut(cols, shift=UP * .3), run_time=.7)
        key = VGroup(*[VGroup(Square(.24, fill_color=c, fill_opacity=1, stroke_width=0), Text(w, font=F, color=SUB_, font_size=22)).arrange(RIGHT, buff=.12)
                       for c, w in ((BLUE_, "in the judge"), (AMBER_, "dropped"), (GREY_, "left out"))]).arrange(RIGHT, buff=.5).to_edge(DOWN, buff=.35)
        X0, BW, Y0, DY = -1.5, 5.0, 2.0, .56
        title = Text("lamella: corrected mask put first", font=F, color=SUB_, font_size=24).move_to([X0 + BW / 2, Y0 + .6, 0])
        luck = DashedLine([X0 + BW * .25, Y0 + .35, 0], [X0 + BW * .25, Y0 - DY * len(LAM) + .1, 0], color=SUB_, stroke_width=3)
        lt = Text("guessing", font=F, color=SUB_, font_size=20).next_to(luck, DOWN, .08)
        self.play(FadeIn(title), Create(luck), FadeIn(lt), run_time=.6)
        bars = []
        for n, (fam, lab, val, after, colour) in enumerate(LAM):
            y = Y0 - DY * n; k = fams.index(fam)
            sq = VectorizedPoint([X0 - .1, y, 0])
            tx = Text(lab, font=F, color=INK_, font_size=24).next_to(sq, LEFT, .15)
            bar = Rectangle(width=BW * val / 100, height=.38, fill_color=GREY_, fill_opacity=1, stroke_width=0).move_to([X0 + BW * val / 200, y, 0])
            num = Text(f"{val:.0f}%", font=F, weight=BOLD, color=INK_, font_size=22).next_to(bar, RIGHT, .12)
            self.play(FadeIn(sq), FadeIn(tx), GrowFromEdge(bar, LEFT), FadeIn(num), run_time=.45)
            bars.append((bar, num, after, colour, y))
        self.play(FadeIn(key), run_time=.4)
        for bar, num, after, colour, y in bars:  # the verdict on each: kept blue, dropped amber, left out grey
            anims = [bar.animate.set_fill(colour)]
            if after:
                val2, why = after
                nb = Rectangle(width=BW * val2 / 100, height=.38, fill_color=colour, fill_opacity=1, stroke_width=0).move_to([X0 + BW * val2 / 200, y, 0])
                nn = Text(f"{val2:.0f}%  {why}", font=F, weight=BOLD, color=colour, font_size=22).next_to(nb, RIGHT, .12)
                anims = [Transform(bar, nb), FadeTransform(num, nn)]
            self.play(*anims, run_time=.35)
        self.wait(1.4)

        # on the volumes the vote works: the masks there make different mistakes
        self.play(*[FadeOut(m) for m in self.mobjects if m not in chips], run_time=.6)
        t3 = Text("vesicles: order of the masks against the truth", font=F, color=SUB_, font_size=24).move_to([X0 + BW / 2, Y0 + .6, 0])
        self.play(FadeIn(t3), run_time=.4)
        for n, (fam, lab, val, colour) in enumerate(VES):
            y = Y0 - .8 - DY * 1.3 * n; k = fams.index(fam)
            sq = VectorizedPoint([X0 - .1, y, 0])
            tx = Text(lab, font=F, color=INK_, font_size=24).next_to(sq, LEFT, .15)
            bar = Rectangle(width=BW * val, height=.45, fill_color=colour, fill_opacity=1, stroke_width=0).move_to([X0 + BW * val / 2, y, 0])
            num = Text(f"{val:.2f}", font=F, weight=BOLD, color=colour, font_size=26).next_to(bar, RIGHT, .12)
            self.play(FadeIn(sq), FadeIn(tx), GrowFromEdge(bar, LEFT), FadeIn(num), run_time=.6)
        self.wait(1.6)

        # what is left: a different recipe for each kind of object, and limits measured on our own masks
        self.play(*[FadeOut(m) for m in self.mobjects if m not in chips], run_time=.5)
        rows = VGroup()
        for obj, parts in RECIPE:
            ps = VGroup()
            for f, w in parts:
                tw = Text(w, font=F, color=BLUE_, font_size=24)
                ps.add(VGroup(RoundedRectangle(corner_radius=.12, width=tw.width + .5, height=.66, stroke_color=BLUE_, stroke_width=3, fill_color=WHITE, fill_opacity=1), tw))
            ps.arrange(RIGHT, buff=.25)
            rows.add(VGroup(Text(obj, font=F, weight=SEMIBOLD, color=INK_, font_size=30), ps).arrange(RIGHT, buff=.4))
        rows.arrange(DOWN, buff=.45, aligned_edge=LEFT)
        for r_ in rows: r_[1].next_to(rows[0][0], RIGHT, .4, coor_mask=[1, 0, 0]).shift(RIGHT * (rows[3][0].width - rows[0][0].width))
        rows.move_to(ORIGIN)
        self.play(LaggedStart(*[FadeIn(r_, shift=UP * .2) for r_ in rows], lag_ratio=.3), run_time=1.6)
        self.wait(2.0)


# The families of techniques.json in two short lines each, and the two we could not use with what the challenge gives us
SHORT = {"Agreement between candidates": ("Masks", "vote"), "Learned quality predictors": ("Learned", "scorers"), "Consistency with the raw image": ("Fit to", "the image"),
         "Shape and topology rules": ("Shape", "rules"), "Uncertainty and confidence": ("Model", "confidence"), "Outside judges": ("Big pretrained", "models"),
         "Guarantees and expert budget": ("Calibrated", "limits"), "Self-consistency in microscopy": ("Microscopy", "self-checks")}
BLOCKED = {"Uncertainty and confidence": "needs the model;\nwe get masks", "Self-consistency in microscopy": "needs two\nhalves of data"}
# Lamella, dev images, corrected mask first among the 4 (experiments.json): family, label, %, (value after, why) or None, verdict colour
LAM = [("Agreement between candidates", "Let the masks vote", 31, None, AMBER_),                                  # 29 to 34%
       ("Outside judges", "Pretrained features (DINOv2)", 17, None, AMBER_),                                     # 15 to 19%
       ("Learned quality predictors", "Reverse classification accuracy", 21, None, AMBER_),                      # 15 to 26% per milling run
       ("Outside judges", "Segment Anything (SAM2)", 46, None, AMBER_),                                          # E11
       ("Learned quality predictors", "Learned mix of 32 signals", 64, (12, "on a new milling run"), AMBER_),     # 8 to 15% on an unseen group
       ("Learned quality predictors", "Our own network", 80, (80, "not on new models"), GREY_),  # judge100; lead not held on own-model masks
       ("Consistency with the raw image", "Fit to the image", 61, None, BLUE_),                                  # energy_l1, sweep of 32 signals
       ("Shape and topology rules", "+ lamella in one piece", 66, None, BLUE_)]                                  # E24, Fred's rule
# Vesicles, order inside a volume against the truth, 5 labelled tomograms (vesicle sweep, 15 Dec)
VES = [("Agreement between candidates", "Let the masks vote", .89, BLUE_), ("Consistency with the raw image", "Fit to the image", .34, AMBER_)]
RECIPE = [("Lamella", [("Consistency with the raw image", "fit to the image"), ("Shape and topology rules", "one piece"), ("Agreement between candidates", "then by agreement")]),
          ("Vesicles", [("Agreement between candidates", "vote that learns whom to trust")]),
          ("Placenta", [("Agreement between candidates", "vote"), ("Consistency with the raw image", "weighted by image fit")]),
          ("Every one", [("Guarantees and expert budget", "limits measured on our masks")])]
