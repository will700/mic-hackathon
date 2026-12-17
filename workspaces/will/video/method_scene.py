"""How Grounded judges, in pictures (Manim), for part 2 of the video. Real data only: dev image img_0146 and its 3 model masks, judged by judge v7
(order A, C, B, which is also their true order by wrong pixels: 0.38%, 0.81%, 1.06%; verdict: ask a person), and dev image img_0023 for the one-piece rule.
The lamella rule of judge v7 (lamella.py), step by step: the mask that fits the image best where the masks differ comes first, one whose lamella
is in pieces goes behind, the rest by agreement. Steps of one rule, not three scores (the other objects have rules of their own: clips.py judge_tree).

usage (Manim lives in its own conda env on Will's workstation, as pip cannot build it here without system headers):
    uv run manim_assets.py                                   # the pictures
    ~/anaconda3/envs/manim/bin/manim -qh --fps 30 method_scene.py Method
    -> media/videos/method_scene/1080p30/Method.mp4, copied to data/_work/video/clips/2a_method_manim.mp4 by the line at the end
"""
import json, os, shutil
from manim import *

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(f"{HERE}/../../..")
A = f"{REPO}/data/_work/video/manim_assets"; OUT = f"{REPO}/data/_work/video/clips"
J = json.load(open(f"{A}/judged.json"))
BLUE_, GREEN_, RED_, INK_, SUB_ = "#1d5fe0", "#2e9e4f", "#e82127", "#141414", "#707070"
config.background_color = WHITE


def pic(name, h):
    m = ImageMobject(f"{A}/{name}.png"); m.height = h; return m


def framed(m, colour="#e2e2e2", w=3):
    return Group(m, SurroundingRectangle(m, color=colour, buff=0, stroke_width=w, corner_radius=0.06))


def tick(colour=GREEN_):
    return VMobject(stroke_color=colour, stroke_width=10).set_points_as_corners([[-.35, 0, 0], [-.1, -.28, 0], [.4, .32, 0]])


class Method(Scene):
    def title(self, n, words):
        dot = Circle(.28, color=BLUE_, fill_opacity=1, stroke_width=0)
        num = Text(str(n), font="Inter Variable", weight=BOLD, color=WHITE, font_size=30).move_to(dot)
        t = Text(words, font="Inter Variable", weight=SEMIBOLD, color=BLUE_, font_size=40).next_to(dot, RIGHT, .3)
        return VGroup(dot, num, t).to_edge(UP, buff=.55).set_x(.9)

    def construct(self):
        with register_font(f"{OUT}/Inter.ttf"):
            self.run()

    def run(self):
        # the three masks a lab would have
        masks = [framed(pic(f"mask{i}", 2.6)) for i in range(3)]
        row = Group(*masks).arrange(RIGHT, buff=.45)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * .3) for m in masks], lag_ratio=.25), run_time=1.4)
        qs = [Text("?", font="Inter Variable", weight=BOLD, color=SUB_, font_size=56).next_to(m, UP, .2) for m in masks]
        self.play(*[FadeIn(q) for q in qs], run_time=.5); self.wait(.6)
        strip = Group(*[m.copy() for m in masks]).scale(.42).arrange(DOWN, buff=.25).to_edge(LEFT, buff=.5)
        self.play(*[FadeOut(q) for q in qs], *[m.animate.scale(s.height / m.height).move_to(s.get_center()) for m, s in zip(masks, strip)], run_time=1.0)

        # 1. does it fit the image? where the masks differ, on the image
        t1 = self.title(1, "First: the best fit to the image")
        img = framed(pic("image", 5.4)).shift(RIGHT * .9 + DOWN * .3); dif = pic("differ", 5.4).move_to(img[0])
        self.play(FadeIn(t1), FadeIn(img), run_time=.8)
        self.play(FadeIn(dif), run_time=1.0); self.play(dif.animate.set_opacity(.35), run_time=.5); self.play(dif.animate.set_opacity(1), run_time=.5)
        self.wait(.6)

        # 2. is it physically possible? one piece against pieces
        t2 = self.title(2, "In pieces? It goes behind")
        one = framed(pic("onepiece", 3.4)); bits = framed(pic("pieces", 3.4))
        pair = Group(one, bits).arrange(RIGHT, buff=.5).shift(RIGHT * 1.1 + DOWN * .2)
        self.play(FadeOut(img), FadeOut(dif), FadeOut(t1, shift=UP * .2), FadeIn(t2, shift=UP * .2), FadeIn(pair), run_time=.9)
        ok = tick().next_to(one, DOWN, .3); no = Cross(stroke_color=RED_, stroke_width=10).scale(.32).next_to(bits, DOWN, .3)
        self.play(Create(ok), Create(no), run_time=.8); self.wait(1.0)

        # 3. do the other masks back it up? the three on top of each other, then the vote
        t3 = self.title(3, "The rest: by agreement")
        stack = [m.copy() for m in masks]
        centre = RIGHT * .9 + DOWN * .3
        self.play(FadeOut(pair), FadeOut(ok), FadeOut(no), FadeOut(t2, shift=UP * .2), FadeIn(t3, shift=UP * .2), run_time=.7)
        self.play(*[s.animate.scale(5.4 / s.height).move_to(centre + (i - 1) * (RIGHT * .35 + UP * .25)) for i, s in enumerate(stack)], run_time=1.1)
        vote = framed(pic("vote", 5.4)).move_to(centre)
        self.play(*[s.animate.move_to(centre) for s in stack], run_time=.6)
        self.play(FadeIn(vote), *[FadeOut(s) for s in stack], run_time=.7); self.wait(1.0)

        # the ranking: the strip sorts itself, best first
        self.play(FadeOut(vote), FadeOut(t3, shift=UP * .2), run_time=.6)
        big = Group(*[m.copy() for m in masks]).scale(2.3).arrange(RIGHT, buff=.45).shift(DOWN * .1)
        self.play(*[m.animate.scale(b.height / m.height).move_to(b.get_center()) for m, b in zip(masks, big)], run_time=1.0)
        order = J["order"]; slots = [big[i].get_center() for i in range(3)]
        self.play(*[masks[i].animate.move_to(slots[p]) for p, i in enumerate(order)], run_time=1.2, path_arc=-.6)
        nums = [Text(str(p + 1), font="Inter Variable", weight=BOLD, color=BLUE_ if p == 0 else SUB_, font_size=56).next_to(masks[i], DOWN, .3) for p, i in enumerate(order)]
        best = masks[order[0]]
        self.play(*[FadeIn(n_, shift=UP * .2) for n_ in nums], best[1].animate.set_stroke(BLUE_, 8), run_time=.7); self.wait(.8)

        # the error map on the first one, then the verdict: this image goes to a person
        self.play(*[FadeOut(masks[i]) for i in order[1:]], *[FadeOut(n_) for n_ in nums], run_time=.5)
        em = framed(pic("errormap", 5.4), BLUE_, 8).shift(LEFT * 1.6 + DOWN * .2)
        self.play(best.animate.scale(5.4 / best[0].height).move_to(em), run_time=.9)
        self.play(FadeIn(em), FadeOut(best), run_time=1.0); self.wait(.6)
        icons = VGroup(
            VGroup(Circle(.55, color=GREEN_, stroke_width=6), tick().scale(.7)),
            VGroup(Circle(.55, color=BLUE_, stroke_width=6), Text("?", font="Inter Variable", weight=BOLD, color=BLUE_, font_size=64)),
            VGroup(Circle(.55, color=RED_, stroke_width=6), Arc(.28, PI * .25, PI * 1.5, color=RED_, stroke_width=8).add_tip(tip_length=.18, tip_width=.18)),
        ).arrange(DOWN, buff=.45).next_to(em, RIGHT, 1.2)
        self.play(LaggedStart(*[FadeIn(i, scale=.8) for i in icons], lag_ratio=.2), run_time=.9)
        pick = {"accept": 0, "review": 1, "reject": 2}[J["verdict"]]
        self.play(*[icons[k].animate.set_stroke(opacity=.18).set_fill(opacity=0) if k != 1 else icons[k].animate.set_opacity(.18) for k in range(3) if k != pick], icons[pick][0].animate.set_fill(BLUE_, .12), Indicate(icons[pick], 1.15, color=None), run_time=1.0)
        self.wait(1.5)


if __name__ == "__main__":
    print(__doc__)
