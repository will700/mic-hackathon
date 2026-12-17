"""What judge v7 really does, in pictures (Manim), for part 2 of the video. Two scenes, real data only (pictures and numbers from manim_assets.py,
which runs judge v7's own code step by step):

  Inside   a lamella, dev image img_0147 and its 3 model masks (shown as A, B, C; truly wrong 0.24%, 1.63%, 1.33%):
           1 where the masks agree and where they differ; 2 what each material looks like, learned only where all agree (brightness and texture,
           two of the three numbers the judge reads per pixel); 3 each mask's disputed pixels scored against those looks, plus its border length;
           4 one piece; 5 first by image fit, the rest by agreement (the best mask agrees LEAST, so a vote would put it last); 6 the verdict from a
           curve measured on our dev masks, with the three levels of care; 7 the error map from its three parts, against the truly wrong pixels.
  Volumes  vesicles (CryoET020, 8 masks): each against a vote of the other seven that learns how far to trust each mask (STAPLE); placenta (WL011,
           10 masks): masks that fit the image count for more, copies count once; with one or two masks there is no order and a person decides.
           Volumes are shown in 3D only (Will's steer), from cand3d.py.

usage (Manim lives in its own conda env on Will's workstation, as pip cannot build it here without system headers):
    uv run manim_assets.py && uv run cand3d.py vesicles placenta           # the pictures and numbers
    ~/anaconda3/envs/manim/bin/manim -qh --fps 30 method_scene.py Inside Volumes
    -> media/videos/method_scene/1080p30/{Inside,Volumes}.mp4, copied to data/_work/video/clips/2a_judge_inside.mp4 and 2a_judge_volumes.mp4
"""
import json, os, shutil
import numpy as np
from manim import *
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f"{HERE}/../../..")
A = f"{REPO}/data/_work/video/manim_assets"; C3 = f"{REPO}/data/_work/video/cand3d"; OUT = f"{REPO}/data/_work/video/clips"; F = "Inter Variable"
I = json.load(open(f"{A}/inside.json")); J = json.load(open(f"{A}/judged.json"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame_style import OURS as BLUE_, ACCEPT as GREEN_, REJECT as RED_, ACCENT as AMBER_, INK as INK_, SOFT as SUB_, BORDER as LINE_, \
    REVIEW_TEXT, OTHER_TEXT, CARD, use_frame_motion  # shared/video/frame.md: BLUE_ is now 'ours', AMBER_ the one accent
MAT = {"1": ("#f5a623", "platinum"), "2": ("#2e9e4f", "lamella"), "4": ("#c9a800", "vacuum"), "0": ("#9a9a9a", "background")}
TEAL_ = "#28b8b0"
use_frame_motion()  # cream page, and every play() eases cubic in-out


def pic(path, h):
    m = ImageMobject(path if path.startswith("/") else f"{A}/{path}.png"); m.height = h; return m


def framed(m, colour=LINE_, w=3):
    return Group(m, SurroundingRectangle(m, color=colour, buff=0, stroke_width=w, corner_radius=.06))


def T(s, size=30, colour=INK_, weight=NORMAL):
    return Text(s, font=F, font_size=size, color=colour, weight=weight)


def tick(colour=GREEN_, s=1.0):
    return VMobject(stroke_color=colour, stroke_width=8).set_points_as_corners([[-.35, 0, 0], [-.1, -.28, 0], [.4, .32, 0]]).scale(s)


def step(n, words):
    dot = Circle(.26, color=BLUE_, fill_opacity=1, stroke_width=0)
    num = T(str(n), 28, WHITE, BOLD).move_to(dot)
    return VGroup(dot, num, T(words, 36, BLUE_, SEMIBOLD).next_to(dot, RIGHT, .25)).to_corner(UL, buff=.5)


def badge(text, colour):
    t = T(text, 26, colour, SEMIBOLD)
    return VGroup(RoundedRectangle(corner_radius=.15, width=t.width + .4, height=t.height + .3, stroke_color=colour, stroke_width=3, fill_color=CARD, fill_opacity=1), t)


class Base(Scene):
    def construct(self):
        with register_font(f"{OUT}/Inter.ttf"):
            self.run()

    def swap(self, old, new, *more, t=.6):
        self.play(FadeOut(old, shift=UP * .2), FadeIn(new, shift=UP * .2), *more, run_time=t)


class Inside(Base):
    def run(self):
        names = "ABC"; order = J["order"]; wrong = J["wrong_share"]
        # the three masks a lab would have, then a strip on the left that stays all scene
        masks = [framed(pic(f"mask{i}", 2.5)) for i in range(3)]
        Group(*masks).arrange(RIGHT, buff=.45).shift(DOWN * .2)
        labels = [T(n, 30, SUB_, SEMIBOLD).next_to(m, DOWN, .2) for n, m in zip(names, masks)]
        self.play(LaggedStart(*[FadeIn(Group(m, l), shift=UP * .3) for m, l in zip(masks, labels)], lag_ratio=.25), run_time=1.3); self.wait(.5)
        strip = [Group(m.copy(), l.copy()) for m, l in zip(masks, labels)]
        for k, s in enumerate(strip):
            s[0].scale(1.25 / s[0].height); s[1].scale(.8).next_to(s[0], LEFT, .15); s.move_to([-5.7, 2.0 - 1.75 * k, 0])
        self.play(*[Transform(Group(m, l), s) for m, l, s in zip(masks, labels, strip)], run_time=.9)
        rows = [Group(m, l) for m, l in zip(masks, labels)]

        # 1. where the masks agree, where they differ
        s1 = step(1, "Where do the masks differ?")
        big = framed(pic("agree_differ", 5.6)).shift(RIGHT * 1.0 + DOWN * .35)
        share = T(f"{I['n_differ']:,} of {I['n_pixels']:,} pixels  ({100 * I['n_differ'] / I['n_pixels']:.1f}%)", 26, RED_).next_to(big, DOWN, .2)
        self.play(FadeIn(s1), FadeIn(big), run_time=.8); self.play(FadeIn(share), run_time=.5); self.wait(1.4)

        # 2. learn what each material looks like, only where all three agree
        s2 = step(2, "Learn each material where all agree")
        ax = Axes(x_range=[-3, 3.6, 1], y_range=[-3.4, 4.6, 1], x_length=6.2, y_length=5.0, tips=False,
                  axis_config={"color": SUB_, "stroke_width": 2, "include_ticks": False}).shift(RIGHT * 1.4 + DOWN * .45)
        xl = T("brightness", 24, SUB_).next_to(ax.x_axis, DOWN, .15).align_to(ax.x_axis, RIGHT)
        yl = T("texture", 24, SUB_).rotate(PI / 2).next_to(ax.y_axis, LEFT, .15).align_to(ax.y_axis, UP)
        self.swap(s1, s2, FadeOut(big), FadeOut(share), Create(ax), FadeIn(xl), FadeIn(yl), t=.9)
        clouds, ells, tags = VGroup(), VGroup(), VGroup()
        for c, cl in I["clouds"].items():
            col, name = MAT[c]
            clouds.add(VGroup(*[Dot(ax.c2p(*p), radius=.035, color=col, fill_opacity=.55) for p in cl["pts"]]))
            mu, cov = np.array(cl["mean"]), np.array(cl["cov"]); w, v = np.linalg.eigh(cov)
            e = ax.plot_parametric_curve(lambda t, mu=mu, w=w, v=v: mu + 1.6 * (np.cos(t) * np.sqrt(w[0]) * v[:, 0] + np.sin(t) * np.sqrt(w[1]) * v[:, 1]),
                                         t_range=[0, TAU], color=col, stroke_width=4)
            ells.add(e); tags.add(VGroup(Dot(radius=.09, color=col), T(name, 24, col, SEMIBOLD)).arrange(RIGHT, buff=.15))
        tags.arrange(DOWN, aligned_edge=LEFT, buff=.25).next_to(ax, RIGHT, .3).shift(UP * 1.2)
        self.play(LaggedStart(*[FadeIn(c, lag_ratio=.01) for c in clouds], lag_ratio=.2), run_time=1.6)
        self.play(*[Create(e) for e in ells], FadeIn(tags), run_time=1.0); self.wait(.6)

        # 3. score each mask only where they differ: does the image agree with what it says there? plus the length of its borders
        s3 = step(3, "Score each mask where they differ")
        dis = I["disputed"]; dd = VGroup(*[Dot(ax.c2p(*p), radius=.05, color=RED_) for p in dis["pts"]])
        self.swap(s2, s3, *[c.animate.set_opacity(.12) for c in clouds], FadeIn(dd, lag_ratio=.01), t=1.0)
        fp = I["fit_parts"]; mis = [p_["image"] * -1 + p_["border"] for p_ in fp]; scale = 3.2 / max(mis)
        bars = []
        for k in range(3):
            y = rows[k].get_center()[1]
            img_part = Rectangle(width=-fp[k]["image"] * scale, height=.42, fill_color=RED_, fill_opacity=.85, stroke_width=0)
            bord = Rectangle(width=fp[k]["border"] * scale, height=.42, fill_color=SUB_, fill_opacity=.6, stroke_width=0)
            g = VGroup(img_part, bord).arrange(RIGHT, buff=0); g.move_to([-4.6 + g.width / 2, y, 0]); bars.append(g)
        head = VGroup(VGroup(Square(.22, fill_color=RED_, fill_opacity=.85, stroke_width=0), T("image disagrees", 22, SUB_)).arrange(RIGHT, buff=.12),
                      VGroup(Square(.22, fill_color=SUB_, fill_opacity=.6, stroke_width=0), T("border length", 22, SUB_)).arrange(RIGHT, buff=.12)).arrange(RIGHT, buff=.4)
        head.move_to([-3.0, 3.05, 0]).set_z_index(2)
        self.play(FadeOut(s3), FadeIn(head), run_time=.4)
        for k in range(3):
            lab = [l_[k] for l_ in dis["labels"]]
            self.play(*[d.animate.set_color(MAT[str(l_)][0] if str(l_) in MAT else RED_) for d, l_ in zip(dd, lab)],
                      Indicate(rows[k][0], 1.06, color=None), GrowFromEdge(bars[k], LEFT), run_time=.9)
        self.wait(.6)

        # 4. one piece: a lamella is one slab. All three are; a mask in pieces would go behind (img_0023)
        s4 = step(4, "Is the lamella in one piece?")
        self.play(FadeOut(VGroup(ax, xl, yl, ells, tags, dd, *clouds, head)), FadeIn(s4), run_time=.6)
        ticks = [tick(GREEN_, .5).next_to(bars[k], RIGHT, .3) for k in range(3)]
        ex = Group(framed(pic("onepiece", 2.6)), framed(pic("pieces", 2.6))).arrange(RIGHT, buff=.35).shift(RIGHT * 2.9 + DOWN * .3)
        exm = VGroup(tick(GREEN_, .7).next_to(ex[0], DOWN, .25), Cross(stroke_color=RED_, stroke_width=8).scale(.25).next_to(ex[1], DOWN, .25))
        exn = T("another image", 22, SUB_).next_to(ex, UP, .2)
        self.play(*[Create(t_) for t_ in ticks], run_time=.6)
        self.play(FadeIn(ex), FadeIn(exn), Create(exm), run_time=.8); self.wait(1.0)

        # 5. the order: the best fit first, the others by how much they agree. The best mask agrees least: a vote would put it last
        s5 = step(5, "First the best fit, then by agreement")
        ag = [T(f"{100 * a:.2f}%", 26, INK_).next_to(ticks[k], RIGHT, .5) for k, a in enumerate(I["agree"])]
        agh = T("agrees with the others", 22, SUB_).next_to(ag[0], UP, .35)
        self.swap(s4, s5, FadeOut(ex), FadeOut(exm), FadeOut(exn), FadeIn(VGroup(*ag)), FadeIn(agh), t=.7)
        low = int(np.argmin(I["agree"])); note = T("a vote would put it last", 22, AMBER_).next_to(ag[low], RIGHT, .3)
        self.play(ag[low].animate.set_color(AMBER_), FadeIn(note), run_time=.6); self.wait(.8)
        slots = [rows[k].get_center()[1] for k in range(3)]
        everything = [Group(rows[k], bars[k], ticks[k], ag[k]) for k in range(3)]
        self.play(FadeOut(note), *[everything[i].animate.set_y(slots[p]) for p, i in enumerate(order)], run_time=1.0, path_arc=0)
        place = [VGroup(Circle(.24, color=BLUE_ if p == 0 else SUB_, fill_opacity=1, stroke_width=0), T(str(p + 1), 24, WHITE, BOLD)).move_to([-6.75, slots[p], 0]) for p in range(3)]
        truth = [T(f"{100 * wrong[i]:.2f}% wrong", 24, OTHER_TEXT).next_to(ag[i], RIGHT, .5) for i in order]
        truth = [t_.set_y(slots[p]) for p, t_ in enumerate(truth)]
        trh = T("truly", 22, OTHER_TEXT).next_to(truth[0], UP, .35)
        self.play(FadeIn(VGroup(*place)), run_time=.5)
        self.play(FadeIn(VGroup(*truth)), FadeIn(trh), run_time=.7); self.wait(1.4)

        # 6. the verdict: how often masks that agreed this much were good, on our dev images, and three levels of care
        s6 = step(6, "Accept, ask a person, or send back?")
        keep = Group(*everything, *place)
        self.play(FadeOut(VGroup(*truth, trh, agh)), FadeOut(Group(*[everything[i][1:] for i in range(3)])), FadeOut(s5), FadeIn(s6), run_time=.6)
        cx = Axes(x_range=[.945, 1.0, .01], y_range=[0, 1, .25], x_length=7.4, y_length=4.4, tips=False,
                  axis_config={"color": SUB_, "stroke_width": 2, "include_ticks": False}).shift(RIGHT * 1.6 + DOWN * .5)
        cxl = T("how much the first mask agrees", 22, SUB_).next_to(cx.x_axis, DOWN, .2)
        cyl = T("good, of the masks we tested", 22, SUB_).rotate(PI / 2).next_to(cx.y_axis, LEFT, .2)
        curve = VMobject(color=BLUE_, stroke_width=5).set_points_as_corners([cx.c2p(x, y) for x, y in zip(I["iso_x"], I["iso_y"])] + [cx.c2p(1.0, 1.0)])
        self.play(Create(cx), FadeIn(cxl), FadeIn(cyl), run_time=.6); self.play(Create(curve), run_time=1.0)
        lines = VGroup()
        for mode, y in I["accept_from"].items():
            l_ = DashedLine(cx.c2p(.945, y), cx.c2p(1.0, y), color=GREEN_, stroke_width=3, dash_length=.12)
            lines.add(VGroup(l_, T(mode, 22, GREEN_).next_to(l_, RIGHT, .15)))
        rb = DashedLine(cx.c2p(.945, I["reject_below"]), cx.c2p(1.0, I["reject_below"]), color=RED_, stroke_width=3, dash_length=.12)
        lines.add(VGroup(rb, T("send back", 22, RED_).next_to(rb, RIGHT, .15)))
        self.play(LaggedStart(*[Create(l_) for l_ in lines], lag_ratio=.2), run_time=1.0)
        top_ag = I["agree"][order[0]]; pt = Dot(cx.c2p(top_ag, I["quality"]), radius=.12, color=BLUE_)
        guide = DashedLine(cx.c2p(top_ag, 0), cx.c2p(top_ag, I["quality"]), color=BLUE_, stroke_width=2)
        self.play(Create(guide), FadeIn(pt, scale=2), run_time=.8)
        q = T(f"{100 * I['quality']:.0f} in 100 were good", 26, BLUE_).next_to(pt, LEFT, .3).shift(UP * .35)
        verdict = badge("below all three: ask a person", REVIEW_TEXT).next_to(cx, UP, .1).shift(RIGHT * .6)
        self.play(FadeIn(q), run_time=.5); self.play(FadeIn(verdict, scale=.9), run_time=.6); self.wait(1.4)

        # 7. the error map of the first mask, from three parts; then where it was truly wrong
        s7 = step(7, "Where is it probably wrong?")
        self.play(FadeOut(VGroup(cx, cxl, cyl, curve, lines, pt, guide, q, verdict)), FadeOut(keep), FadeOut(s6), FadeIn(s7), run_time=.7)
        parts = [("em_apart", "the others disagree"), ("em_odd", "the image disagrees"), ("pieces", "impossible: loose bits")]
        ps = Group(*[Group(framed(pic(n, 1.55)), T(w, 22, SUB_)).arrange(DOWN, buff=.1) for n, w in parts]).arrange(DOWN, buff=.22).to_edge(LEFT, buff=.6).to_edge(DOWN, buff=.25)
        self.play(LaggedStart(*[FadeIn(p_, shift=RIGHT * .3) for p_ in ps], lag_ratio=.3), run_time=1.3)
        full = framed(pic("em_full", 5.6), BLUE_, 6).shift(RIGHT * 2.2 + DOWN * .3)
        arrows = VGroup(*[Arrow(p_[0].get_right(), full.get_left(), buff=.15, color=SUB_, stroke_width=4, max_tip_length_to_length_ratio=.08) for p_ in ps])
        self.play(Create(arrows), FadeIn(full), run_time=1.0); self.wait(.8)
        tr = pic("em_truth", 5.6).move_to(full[0]).set_opacity(0)
        found = T(f"{100 * I['wrong_found_top10']:.0f}% of its truly wrong pixels are in the reddest 10%", 26, INK_).next_to(full, DOWN, .2)
        self.play(tr.animate.set_opacity(1), run_time=.8); self.play(FadeIn(found), run_time=.5)
        self.play(tr.animate.set_opacity(0), run_time=.6); self.play(tr.animate.set_opacity(1), run_time=.6); self.wait(1.6)


class Volumes(Base):
    def run(self):
        V = json.load(open(f"{A}/vesicles.json")); P = json.load(open(f"{A}/placenta.json"))

        # vesicles: 8 masks, each against a vote of the other seven, which learns how far to trust each mask (STAPLE)
        s1 = step(1, "Vesicles: each mask against a vote of the others")
        ves = [framed(pic(f"{C3}/{V['case']}_{f}.png", 1.9)) for f in V["files"]]
        grid = Group(*ves).arrange_in_grid(2, 4, buff=(.3, .75)).shift(DOWN * .25)
        self.play(FadeIn(s1), LaggedStart(*[FadeIn(v, scale=.9) for v in ves], lag_ratio=.08), run_time=1.6)
        hub = Circle(.55, color=TEAL_, fill_opacity=.15, stroke_width=4).move_to(grid.get_center())
        hubt = T("vote", 24, TEAL_, SEMIBOLD).move_to(hub)
        lines = VGroup(*[Line(hub.get_center(), v.get_center(), color=TEAL_, stroke_width=2).set_opacity(.5) for v in ves])
        self.play(Create(lines), FadeIn(hub), FadeIn(hubt), run_time=.8)
        trust = T("it learns whom to trust: how often each mask marks what is there", 24, SUB_).next_to(grid, DOWN, .35)
        self.play(FadeIn(trust), *[l_.animate.set_stroke(width=2 + 10 * (s - min(V["scores"])) / (max(V["scores"]) - min(V["scores"]))) for l_, s in zip(lines, V["scores"])], run_time=1.0)
        sc = [T(f"{s:.2f}", 26, TEAL_, SEMIBOLD).next_to(v, DOWN, .1) for v, s in zip(ves, V["scores"])]
        self.play(FadeOut(lines), FadeOut(hub), FadeOut(hubt), FadeIn(VGroup(*sc)), run_time=.7); self.wait(.4)
        order = list(np.argsort(V["scores"])[::-1]); spots = [v.get_center() for v in ves]
        self.play(*[Group(ves[i], sc[i]).animate.move_to(spots[p] + DOWN * .25 * 0) for p, i in enumerate(order)], run_time=1.1)
        for p, i in enumerate(order): sc[i].next_to(ves[i], DOWN, .1)
        tr = [T(f"true {d:.2f}", 22, OTHER_TEXT).next_to(sc[i], DOWN, .05) for i, d in enumerate(V["dice_true"])]
        self.play(FadeIn(VGroup(*tr)), FadeOut(trust), run_time=.6); self.wait(1.4)

        # placenta: 10 masks, those that fit the image count for more; copies count once
        s2 = step(2, "Placenta: masks that fit the image count for more")
        self.play(FadeOut(Group(*ves, *sc, *tr)), FadeOut(s1), FadeIn(s2), run_time=.6)
        pla = [framed(pic(f"{C3}/{P['case']}_{f}.png", 1.55)) for f in P["files"]]
        pg = Group(*pla).arrange_in_grid(2, 5, buff=(.25, 1.25)).shift(DOWN * .3)
        self.play(LaggedStart(*[FadeIn(p_, scale=.9) for p_ in pla], lag_ratio=.06), run_time=1.3)
        wb = [Rectangle(width=1.8 * w, height=.18, fill_color=TEAL_, fill_opacity=.9, stroke_width=0).next_to(p_, DOWN, .12).align_to(p_, LEFT) for p_, w in zip(pla, P["weight"])]
        wl = T("weight in the vote: how well it fits the image", 22, SUB_).next_to(pg, UP, .25)
        self.play(*[GrowFromEdge(b, LEFT) for b in wb], FadeIn(wl), run_time=.9)
        cp = [i for i, c in enumerate(P["copies"]) if c]
        if cp:
            link = ArcBetweenPoints(pla[cp[0]].get_top(), pla[cp[1]].get_top(), angle=-PI / 3, color=AMBER_, stroke_width=4)
            ct = T("the same file twice: counts once", 22, AMBER_).next_to(pg, DOWN, .55)
            self.play(Create(link), FadeIn(ct), run_time=.7)
        best = int(np.argmax(P["rank"])); tb = int(np.argmax(P["dice_true"]))
        self.play(pla[best][1].animate.set_stroke(BLUE_, 7), run_time=.5)
        lab = T("first" + (", and truly the best" if best == tb else ""), 24, BLUE_, SEMIBOLD).next_to(wb[best], DOWN, .12)
        self.play(FadeIn(lab), run_time=.5); self.wait(1.4)

        # one or two masks: no order and no Accept, a person decides
        s3 = step(3, "One or two masks: a person decides")
        self.play(FadeOut(Group(*pla, *wb, wl, lab, *([link, ct] if cp else []))), FadeOut(s2), FadeIn(s3), run_time=.6)
        two = Group(framed(pic(f"{C3}/{V['case']}_{V['files'][0]}.png", 2.8)), framed(pic(f"{C3}/{V['case']}_{V['files'][1]}.png", 2.8))).arrange(RIGHT, buff=1.4).shift(DOWN * .2)
        qm = T("?", 90, REVIEW_TEXT, BOLD).move_to(two.get_center())
        why = T("our checks could not tell a good one from a bad one here", 24, SUB_).next_to(two, DOWN, .35)
        self.play(FadeIn(two), run_time=.6); self.play(FadeIn(qm, scale=1.4), FadeIn(why), run_time=.6); self.wait(1.8)


if __name__ == "__main__":
    print(__doc__)
