"""Inside Judge v7: zoomed-out architecture + smooth camera zooms into each real component (Manim).

Images over words — real microscopy data and real internal plots throughout:
  - img_0146 (agree/differ, Gaussian feature clouds, isotonic curve, error map) from inside.json
  - img_0023 (one slab vs split pieces)
  - CryoET020 (3D vesicles + 8-mask STAPLE scores from vesicles.json)
  - WL011 (3D placenta + 10-mask image-weighted vote scores from placenta.json)

Usage:
    ~/anaconda3/envs/manim/bin/manim -qh --fps 30 judge_arch_scene.py JudgeArchitecture
    ~/anaconda3/envs/manim/bin/manim -qh -s judge_arch_scene.py JudgeArchitecture
"""
import json
import os
import numpy as np
from manim import *
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(f"{HERE}/../../..")
VID = f"{REPO}/data/_work/video"
A = f"{VID}/manim_assets"
OUT = f"{VID}/clips"
FONT_FILE = f"{OUT}/Inter.ttf"
F = "Inter Variable"

INSIDE = json.load(open(f"{A}/inside.json"))
JUDGED = json.load(open(f"{A}/judged.json"))
VES = json.load(open(f"{A}/vesicles.json"))
PLA = json.load(open(f"{A}/placenta.json"))

# Grounded palette, from shared/video/frame.md (17 Dec): BLUE_ is now 'ours', the three results only for results, cream page
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame_style import OURS as BLUE_, OURS_SOFT as BLUE_SOFT, ACCEPT as GREEN_, ACCEPT_SOFT as GREEN_SOFT, REJECT as RED_, REJECT_SOFT as RED_SOFT, \
    REVIEW, REVIEW_SOFT, REVIEW_TEXT, INK as INK_, SOFT as SUB_, BORDER as LINE_, OTHER, OTHER_TEXT, MATERIALS, use_frame_motion
TEAL_ = "#1fa19a"
TEAL_SOFT = "#e8f7f6"
BROWN_ = "#9a6324"
BROWN_SOFT = "#f6efe7"
AMBER_ = MATERIALS["platinum"]  # the platinum material
SLATE_ = OTHER_TEXT
CARD_BG = "#fbfaf6"

use_frame_motion()


def txt(s, size=16, color=INK_, weight=NORMAL):
    return Text(s, font=F, font_size=size, color=color, weight=weight)


def pill(label, color=BLUE_, fill=BLUE_SOFT, font_size=11, pad_x=0.11, h=0.24):
    t = txt(label, size=font_size, color=color, weight=MEDIUM)
    w = max(t.width + 2 * pad_x, 0.36)
    r = RoundedRectangle(
        corner_radius=h / 2,
        width=w,
        height=h,
        fill_color=fill,
        fill_opacity=1,
        stroke_color=color,
        stroke_width=1.4,
    )
    t.move_to(r)
    return VGroup(r, t)


def framed_img(path, height=0.92, border=LINE_, sw=1.8):
    im = ImageMobject(path)
    im.height = height
    box = SurroundingRectangle(im, color=border, buff=0, stroke_width=sw, corner_radius=0.05)
    return Group(im, box)


def arrow_tip(point, direction, color=LINE_, size=0.095):
    u = np.array(direction, float)
    u = u / (np.linalg.norm(u) + 1e-9)
    n = np.array([-u[1], u[0], 0.0])
    p = np.array(point, float)
    return Polygon(
        p,
        p - size * 1.45 * u + size * 0.72 * n,
        p - size * 1.45 * u - size * 0.72 * n,
        fill_color=color,
        fill_opacity=1,
        stroke_width=0,
    )


def bezier_connector(start, end, color="#c9bfa6", sw=2.2, tip=True):
    dx = (end[0] - start[0]) * 0.5
    p0 = np.array([start[0], start[1], 0.0])
    p3 = np.array([end[0], end[1], 0.0])
    c1 = np.array([start[0] + dx, start[1], 0.0])
    c2 = np.array([end[0] - dx, end[1], 0.0])
    curve = CubicBezier(p0, c1, c2, p3, color=color, stroke_width=sw)
    if tip:
        return VGroup(curve, arrow_tip(p3, [1, 0, 0], color=color, size=0.085))
    return curve


def check_badge(ok=True, r=0.11):
    col = GREEN_ if ok else RED_
    c = Circle(radius=r, fill_color=col, fill_opacity=1, stroke_color=WHITE, stroke_width=1.8)
    s = r / 0.14
    if ok:
        sym = VMobject(stroke_color=WHITE, stroke_width=2.8).set_points_as_corners(
            [[-0.06 * s, 0.0, 0], [-0.015 * s, -0.05 * s, 0], [0.065 * s, 0.055 * s, 0]]
        )
    else:
        sym = VGroup(
            Line([-0.048 * s, -0.048 * s, 0], [0.048 * s, 0.048 * s, 0], stroke_color=WHITE, stroke_width=2.8),
            Line([-0.048 * s, 0.048 * s, 0], [0.048 * s, -0.048 * s, 0], stroke_color=WHITE, stroke_width=2.8),
        )
    return VGroup(c, sym)


def build_gaussian_plot(width=1.42, height=0.92):
    """Real 2D Gaussian feature-space clouds from inside.json."""
    bg = RoundedRectangle(
        corner_radius=0.06, width=width, height=height,
        fill_color="#fbfaf6", fill_opacity=1, stroke_color=LINE_, stroke_width=1.5,
    )
    x_min, x_max, y_min, y_max = -2.4, 2.8, -2.0, 3.6
    pad_l, pad_r, pad_b, pad_t = 0.10, 0.08, 0.10, 0.08
    pw, ph = width - pad_l - pad_r, height - pad_b - pad_t

    def to_pt(x, y):
        nx = np.clip((x - x_min) / (x_max - x_min), 0, 1)
        ny = np.clip((y - y_min) / (y_max - y_min), 0, 1)
        return np.array([-width / 2 + pad_l + nx * pw, -height / 2 + pad_b + ny * ph, 0.0])

    ax_x = Line(to_pt(x_min, y_min), to_pt(x_max, y_min), color="#d3cdbd", stroke_width=1.0)
    ax_y = Line(to_pt(x_min, y_min), to_pt(x_min, y_max), color="#d3cdbd", stroke_width=1.0)

    ellipses, cloud_dots = VGroup(), VGroup()
    theta = np.linspace(0, 2 * np.pi, 44)
    uc = np.vstack([np.cos(theta), np.sin(theta)])
    for cid, (col, opac) in (("2", (MATERIALS["lamella"], 0.22)), ("1", (AMBER_, 0.28)), ("0", ("#9a9a9a", 0.16))):  # materials
        if cid not in INSIDE["clouds"]:
            continue
        cl = INSIDE["clouds"][cid]
        mu, cov = np.array(cl["mean"], float), np.array(cl["cov"], float)
        vals, vecs = np.linalg.eigh(cov)
        pts = mu[:, None] + vecs @ (np.sqrt(np.maximum(vals, 1e-4))[:, None] * 1.7 * uc)
        ellipses.add(Polygon(*[to_pt(pts[0, k], pts[1, k]) for k in range(pts.shape[1])],
                             fill_color=col, fill_opacity=opac, stroke_color=col, stroke_width=1.5))
        for px, py in cl["pts"][:22]:
            cloud_dots.add(Dot(to_pt(px, py), radius=0.015, color=col, fill_opacity=0.65))

    disp_dots = VGroup(*[Dot(to_pt(px, py), radius=0.020, color=RED_, fill_opacity=0.92) for px, py in INSIDE["disputed"]["pts"][:28]])
    return VGroup(bg, ax_x, ax_y, ellipses, cloud_dots, disp_dots)


def build_calibration_plot(width=1.32, height=0.92):
    """Real isotonic calibration curve from inside.json."""
    bg = RoundedRectangle(
        corner_radius=0.06, width=width, height=height,
        fill_color="#fbfaf6", fill_opacity=1, stroke_color=LINE_, stroke_width=1.5,
    )
    iso_x, iso_y = np.array(INSIDE["iso_x"], float), np.array(INSIDE["iso_y"], float)
    x_min, x_max = float(iso_x.min()), float(iso_x.max())
    pad_l, pad_r, pad_b, pad_t = 0.12, 0.08, 0.12, 0.08
    pw, ph = width - pad_l - pad_r, height - pad_b - pad_t

    def to_pt(x, y):
        nx = np.clip((x - x_min) / max(x_max - x_min, 1e-6), 0, 1)
        return np.array([-width / 2 + pad_l + nx * pw, -height / 2 + pad_b + np.clip(y, 0, 1) * ph, 0.0])

    acc_y, rej_y = INSIDE["accept_from"]["balanced"], INSIDE["reject_below"]
    acc_band = Polygon(to_pt(x_min, acc_y), to_pt(x_max, acc_y), to_pt(x_max, 1.0), to_pt(x_min, 1.0),
                       fill_color=GREEN_, fill_opacity=0.16, stroke_width=0)
    rej_band = Polygon(to_pt(x_min, 0.0), to_pt(x_max, 0.0), to_pt(x_max, rej_y + 0.07), to_pt(x_min, rej_y + 0.07),
                       fill_color=RED_, fill_opacity=0.16, stroke_width=0)
    acc_line = DashedLine(to_pt(x_min, acc_y), to_pt(x_max, acc_y), color=GREEN_, stroke_width=1.2, dash_length=0.05)
    ax_x = Line(to_pt(x_min, 0.0), to_pt(x_max, 0.0), color="#d3cdbd", stroke_width=1.0)
    ax_y = Line(to_pt(x_min, 0.0), to_pt(x_min, 1.0), color="#d3cdbd", stroke_width=1.0)
    curve = VMobject(color=BLUE_, stroke_width=2.2).set_points_as_corners([to_pt(x, y) for x, y in zip(iso_x, iso_y)])
    top_pt = to_pt(max(INSIDE["agree"]), INSIDE["quality"])
    dot_o = Dot(top_pt, radius=0.055, color=BLUE_, fill_opacity=0.26)
    dot_i = Dot(top_pt, radius=0.030, color=BLUE_, fill_opacity=1.0)
    return VGroup(bg, acc_band, rej_band, acc_line, ax_x, ax_y, curve, dot_o, dot_i)


def build_mini_bars(values, color=TEAL_, width=1.42, height=0.88):
    """Real sorted score bars (STAPLE for vesicles, image-weighted vote for placenta)."""
    bg = RoundedRectangle(
        corner_radius=0.06, width=width, height=height,
        fill_color="#fbfaf6", fill_opacity=1, stroke_color=LINE_, stroke_width=1.4,
    )
    vals = sorted(values, reverse=True)
    lo, hi = min(vals) * 0.92, max(vals)
    n = len(vals)
    pad_x, pad_b, pad_t = 0.12, 0.12, 0.14
    bw = (width - 2 * pad_x) / n * 0.72
    step = (width - 2 * pad_x) / n
    max_h = height - pad_b - pad_t
    bars = VGroup()
    for i, v in enumerate(vals):
        frac = np.clip((v - lo) / max(hi - lo, 1e-6), 0.18, 1.0)
        bh = max_h * frac
        x = -width / 2 + pad_x + (i + 0.5) * step
        y = -height / 2 + pad_b + bh / 2
        bars.add(RoundedRectangle(
            corner_radius=0.02, width=bw, height=bh,
            fill_color=color if i == 0 else "#e3ddcf",
            fill_opacity=1.0 if i == 0 else 0.85,
            stroke_color=color if i == 0 else OTHER,
            stroke_width=1.0,
        ).move_to([x, y, 0]))
    return VGroup(bg, bars)


def mini_icon_box(label, color, icon_mob, w=0.92, h=0.62):
    r = RoundedRectangle(corner_radius=0.07, width=w, height=h, fill_color="#fbfaf6", fill_opacity=1, stroke_color=LINE_, stroke_width=1.3)
    icon_mob.move_to(r.get_center() + UP * 0.08)
    t = txt(label, size=8.5, color=color, weight=MEDIUM).move_to(r.get_center() + DOWN * 0.20)
    return VGroup(r, icon_mob, t)


class JudgeArchitecture(MovingCameraScene):
    def construct(self):
        with register_font(FONT_FILE):
            self.build_scene()

    def build_scene(self):
        self.camera.frame.save_state()

        # ------------------------------------------------------------------
        # 0. HEADER (minimal, crisp)
        # ------------------------------------------------------------------
        h_title = txt("Judge v7", size=32, color=INK_, weight=BOLD)
        h_badge = pill("No neural network  ·  Runs locally", BLUE_, BLUE_SOFT, font_size=12, pad_x=0.14, h=0.28)
        header = VGroup(h_title, h_badge).arrange(RIGHT, buff=0.24).to_edge(UP, buff=0.24).to_edge(LEFT, buff=0.40)
        h_rule = Line([-6.70, 3.06, 0], [6.70, 3.06, 0], color=LINE_, stroke_width=1.4)

        # ------------------------------------------------------------------
        # 1. COLUMN 1: INPUTS + DEDUP / ROUTER
        # ------------------------------------------------------------------
        in_x = -5.82
        in_lbl = txt("Inputs", size=17, color=INK_, weight=BOLD).move_to([in_x, 2.72, 0])

        in_lam = framed_img(f"{A}/mask0.png", height=0.80, border=BLUE_, sw=1.8).move_to([in_x, 2.02, 0])
        in_ves = framed_img(f"{VID}/beauty_vesicles_page.png", height=0.72, border=TEAL_, sw=1.8).move_to([in_x, 1.06, 0])
        in_pla = framed_img(f"{VID}/beauty_placenta_page.png", height=0.72, border=BROWN_, sw=1.8).move_to([in_x, 0.14, 0])
        in_stack = Group(in_lam, in_ves, in_pla)

        # Dedup + Router card
        rt_box = RoundedRectangle(
            corner_radius=0.12, width=1.64, height=1.22,
            fill_color=WHITE, fill_opacity=1, stroke_color=BLUE_, stroke_width=1.8,
        ).move_to([in_x, -1.24, 0])
        sq1 = RoundedRectangle(corner_radius=0.03, width=0.20, height=0.20, fill_color=BLUE_SOFT, fill_opacity=1, stroke_color=BLUE_, stroke_width=1.5)
        sq2 = sq1.copy().shift(RIGHT * 0.07 + DOWN * 0.06)
        m_arr = Arrow(LEFT * 0.10, RIGHT * 0.10, buff=0, stroke_width=2.0, max_tip_length_to_length_ratio=0.45, color=SUB_)
        sq3 = sq1.copy().set_fill(BLUE_, 0.25)
        dedup_ico = VGroup(VGroup(sq1, sq2), m_arr, sq3).arrange(RIGHT, buff=0.07).move_to([in_x, -0.92, 0])
        rt_t1 = txt("SHA-1 dedup", size=10.5, color=INK_, weight=SEMIBOLD).move_to([in_x, -1.28, 0])
        rt_t2 = txt("Route by object & N", size=9.5, color=SUB_).move_to([in_x, -1.56, 0])
        router = VGroup(rt_box, dedup_ico, rt_t1, rt_t2)

        in_to_rt = Arrow([in_x, -0.26, 0], [in_x, -0.60, 0], buff=0, stroke_width=2.2, max_tip_length_to_length_ratio=0.4, color="#c9bfa6")

        # ------------------------------------------------------------------
        # 2. COLUMN 2: INSIDE JUDGE v7 — 4 REAL BRANCHES
        # ------------------------------------------------------------------
        j_x, j_y = -0.58, 0.02
        j_w, j_h = 7.46, 5.76
        judge_shell = RoundedRectangle(
            corner_radius=0.20, width=j_w, height=j_h,
            fill_color=CARD_BG, fill_opacity=1, stroke_color=LINE_, stroke_width=1.8,
        ).move_to([j_x, j_y, 0])

        # 4 rows: Lamella 3+ (tall), Lamella 1-2 (slim), 3D Volumes (tall), Any object (slim)
        y_lam3 = 1.98
        y_lam1 = 0.56
        y_vol  = -0.92
        y_any  = -2.26
        row_ys = [y_lam3, y_lam1, y_vol, y_any]
        row_hs = [1.58, 0.96, 1.66, 0.80]

        in_pipes = VGroup(*[
            bezier_connector([in_x + 0.84, -1.24], [j_x - j_w / 2 - 0.02, ry], color="#c9bfa6", sw=2.1)
            for ry in row_ys
        ])

        def row_card(y, h, accent):
            return RoundedRectangle(
                corner_radius=0.12, width=7.14, height=h,
                fill_color=WHITE, fill_opacity=1, stroke_color=accent, stroke_width=1.7,
            ).move_to([j_x, y, 0])

        # --- BRANCH 1: LAMELLA (3+ MASKS) ---
        b1_box = row_card(y_lam3, row_hs[0], BLUE_)
        b1_tag = pill("Lamella  3+", BLUE_, BLUE_SOFT, 10, 0.10, 0.22).move_to([-3.52, y_lam3 + 0.60, 0])

        b1_img1 = framed_img(f"{A}/agree_differ.png", height=0.88, border=LINE_, sw=1.5).move_to([-3.32, y_lam3 - 0.02, 0])
        b1_cap1 = txt("Disputed", size=9, color=SUB_).next_to(b1_img1, DOWN, buff=0.04)

        b1_gplot = build_gaussian_plot(width=1.34, height=0.88).move_to([-1.66, y_lam3 - 0.02, 0])
        b1_cap2 = txt("Gaussian fit", size=9, color=BLUE_, weight=MEDIUM).next_to(b1_gplot, DOWN, buff=0.04)

        b1_p_ok = framed_img(f"{A}/onepiece.png", height=0.72, border=GREEN_, sw=1.6).move_to([-0.18, y_lam3 + 0.06, 0])
        b1_ok_b = check_badge(True, 0.095).move_to(b1_p_ok.get_corner(UR) + DL * 0.10)
        b1_p_no = framed_img(f"{A}/pieces.png", height=0.72, border=RED_, sw=1.6).move_to([0.94, y_lam3 + 0.06, 0])
        b1_no_b = check_badge(False, 0.095).move_to(b1_p_no.get_corner(UR) + DL * 0.10)
        b1_cap3 = txt("1-piece gate", size=9, color=GREEN_, weight=MEDIUM).move_to([0.38, y_lam3 - 0.56, 0])

        b1_cplot = build_calibration_plot(width=1.22, height=0.88).move_to([2.32, y_lam3 - 0.02, 0])
        b1_cap4 = txt("Calibrate", size=9, color=BLUE_, weight=MEDIUM).next_to(b1_cplot, DOWN, buff=0.04)

        b1_a1 = Arrow([-2.62, y_lam3 - 0.02, 0], [-2.36, y_lam3 - 0.02, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=BLUE_)
        b1_a2 = Arrow([-0.96, y_lam3 - 0.02, 0], [-0.75, y_lam3 - 0.02, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=GREEN_)
        b1_a3 = Arrow([1.48, y_lam3 - 0.02, 0], [1.68, y_lam3 - 0.02, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=BLUE_)

        branch1 = Group(
            b1_box, b1_tag, b1_img1, b1_cap1, b1_a1, b1_gplot, b1_cap2,
            b1_a2, b1_p_ok, b1_ok_b, b1_p_no, b1_no_b, b1_cap3, b1_a3, b1_cplot, b1_cap4,
        )

        # --- BRANCH 2: LAMELLA (1-2 MASKS) ---
        b2_box = row_card(y_lam1, row_hs[1], "#5d7c38")
        b2_tag = pill("Lamella  1–2", BLUE_, BLUE_SOFT, 10, 0.10, 0.22).move_to([-3.46, y_lam1, 0])

        # 4 tiny visual icons for the 5-check single-mask score
        ic_frag = VGroup(Dot(LEFT * 0.14, radius=0.055, color=RED_), Dot(UP * 0.07, radius=0.04, color=RED_), Dot(RIGHT * 0.15 + DOWN * 0.04, radius=0.035, color=RED_))
        ic_hole = VGroup(Circle(0.11, fill_color=GREEN_, fill_opacity=0.35, stroke_color=GREEN_, stroke_width=1.6), Circle(0.042, fill_color=RED_, fill_opacity=1, stroke_width=0))
        ic_edge = VGroup(Line(LEFT * 0.16 + DOWN * 0.08, RIGHT * 0.16 + UP * 0.08, color=INK_, stroke_width=2.2), DashedLine(LEFT * 0.16 + DOWN * 0.08, RIGHT * 0.16 + UP * 0.08, color=BLUE_, stroke_width=2.4))
        b2_c1 = mini_icon_box("Fragments", RED_, ic_frag, 0.95, 0.64)
        b2_c2 = mini_icon_box("Holes", GREEN_, ic_hole, 0.85, 0.64)
        b2_c3 = mini_icon_box("Edges", BLUE_, ic_edge, 0.85, 0.64)
        b2_checks = VGroup(b2_c1, b2_c2, b2_c3).arrange(RIGHT, buff=0.14).move_to([-1.25, y_lam1, 0])

        b2_em = framed_img(f"{A}/em_impossible.png", height=0.66, border=RED_, sw=1.5).move_to([0.92, y_lam1, 0])
        b2_em_lbl = txt("EM-3", size=9.5, color=RED_, weight=SEMIBOLD).next_to(b2_em, RIGHT, buff=0.10)
        b2_ask = pill("→ Ask you", REVIEW_TEXT, REVIEW_SOFT, 10, 0.10, 0.24).move_to([2.38, y_lam1, 0])
        b2_a1 = Arrow([0.16, y_lam1, 0], [0.38, y_lam1, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=SUB_)
        branch2 = Group(b2_box, b2_tag, b2_checks, b2_a1, b2_em, b2_em_lbl, b2_ask)

        # --- BRANCH 3: 3D VOLUMES (VESICLES + PLACENTA) ---
        b3_box = row_card(y_vol, row_hs[2], TEAL_)
        b3_tag = pill("3D Volumes  3+", TEAL_, TEAL_SOFT, 10, 0.10, 0.22).move_to([-3.38, y_vol + 0.64, 0])

        # Left half: Vesicles (STAPLE EM)
        b3_ves_img = framed_img(f"{VID}/beauty_vesicles_page.png", height=0.92, border=TEAL_, sw=1.6).move_to([-3.12, y_vol - 0.04, 0])
        b3_ves_cap = txt("Vesicles", size=9.5, color=TEAL_, weight=SEMIBOLD).next_to(b3_ves_img, DOWN, buff=0.04)
        b3_ves_bars = build_mini_bars(VES["scores"], color=TEAL_, width=1.42, height=0.92).move_to([-1.36, y_vol - 0.04, 0])
        b3_ves_bcap = txt("STAPLE EM (LOO)", size=9.5, color=TEAL_, weight=MEDIUM).next_to(b3_ves_bars, DOWN, buff=0.04)
        b3_a1 = Arrow([-2.28, y_vol - 0.04, 0], [-2.10, y_vol - 0.04, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=TEAL_)

        # Subtle vertical divider
        b3_div = DashedLine([-0.46, y_vol + 0.56, 0], [-0.46, y_vol - 0.64, 0], color=LINE_, stroke_width=1.4, dash_length=0.07)

        # Right half: Placenta (Image-weighted vote)
        b3_pla_img = framed_img(f"{VID}/beauty_placenta_page.png", height=0.92, border=BROWN_, sw=1.6).move_to([0.46, y_vol - 0.04, 0])
        b3_pla_cap = txt("Placenta", size=9.5, color=BROWN_, weight=SEMIBOLD).next_to(b3_pla_img, DOWN, buff=0.04)
        b3_pla_bars = build_mini_bars(PLA["rank"], color=BROWN_, width=1.42, height=0.92).move_to([2.18, y_vol - 0.04, 0])
        b3_pla_bcap = txt("Image-weighted vote", size=9.5, color=BROWN_, weight=MEDIUM).next_to(b3_pla_bars, DOWN, buff=0.04)
        b3_a2 = Arrow([1.30, y_vol - 0.04, 0], [1.44, y_vol - 0.04, 0], buff=0, stroke_width=1.8, max_tip_length_to_length_ratio=0.45, color=BROWN_)

        branch3 = Group(
            b3_box, b3_tag,
            b3_ves_img, b3_ves_cap, b3_a1, b3_ves_bars, b3_ves_bcap,
            b3_div,
            b3_pla_img, b3_pla_cap, b3_a2, b3_pla_bars, b3_pla_bcap,
        )

        # --- BRANCH 4: ANY UNKNOWN OBJECT ---
        b4_box = row_card(y_any, row_hs[3], OTHER)
        b4_tag = pill("Any object", SLATE_, "#f0ede4", 10, 0.10, 0.22).move_to([-3.54, y_any, 0])
        b4_s1 = pill("≥5 binary → STAPLE", TEAL_, TEAL_SOFT, 9.5, 0.10, 0.24)
        b4_s2 = pill("3–4 / multi → Dice", BLUE_, BLUE_SOFT, 9.5, 0.10, 0.24)
        b4_s3 = pill("1–2 → Pieces + Edges", SLATE_, "#f0ede4", 9.5, 0.10, 0.24)
        b4_row = VGroup(b4_s1, b4_s2, b4_s3).arrange(RIGHT, buff=0.14).move_to([-0.55, y_any, 0])
        b4_ask = pill("→ Ask you", REVIEW_TEXT, REVIEW_SOFT, 10, 0.10, 0.24).move_to([2.38, y_any, 0])
        branch4 = VGroup(b4_box, b4_tag, b4_row, b4_ask)

        # ------------------------------------------------------------------
        # 3. COLUMN 3: OUTPUTS (Ranking, Error map, Verdict)
        # ------------------------------------------------------------------
        out_x, out_w = 4.34, 1.72
        o_ys = [1.76, 0.02, -1.72]
        out_pipes = VGroup(*[
            bezier_connector([j_x + j_w / 2 + 0.02, ry], [out_x - out_w / 2 - 0.02, oy], color="#c9bfa6", sw=2.1)
            for ry, oy in ((y_lam3, o_ys[0]), (y_lam1, o_ys[1]), (y_vol, o_ys[1]), (y_any, o_ys[2]))
        ])

        # Out 1: Ranking
        o1_box = RoundedRectangle(corner_radius=0.12, width=out_w, height=1.50, fill_color=WHITE, fill_opacity=1, stroke_color=LINE_, stroke_width=1.7).move_to([out_x, o_ys[0], 0])
        o1_h = txt("Ranking", size=15, color=INK_, weight=BOLD).move_to([out_x - 0.70, o_ys[0] + 0.50, 0], aligned_edge=LEFT)
        ordered = [f"Mask {JUDGED['models'][i]}" for i in JUDGED["order"]]
        bars = VGroup()
        for k, (rk, bw, col, bg, nm) in enumerate([("#1", 1.12, BLUE_, BLUE_SOFT, ordered[0]), ("#2", 0.86, SLATE_, "#f0ede4", ordered[1]), ("#3", 0.66, OTHER, "#f7f5ef", ordered[2])]):
            by = o_ys[0] + 0.10 - 0.32 * k
            rl = txt(rk, size=11, color=col, weight=BOLD).move_to([out_x - 0.70, by, 0], aligned_edge=LEFT)
            br = RoundedRectangle(corner_radius=0.04, width=bw, height=0.20, fill_color=bg, fill_opacity=1, stroke_color=col, stroke_width=1.3).move_to([out_x - 0.42 + bw / 2, by, 0])
            sl = txt(nm, size=9, color=col, weight=MEDIUM).move_to(br.get_left() + RIGHT * 0.28)
            bars.add(VGroup(rl, br, sl))
        o1 = VGroup(o1_box, o1_h, bars)

        # Out 2: Error map
        o2_box = RoundedRectangle(corner_radius=0.12, width=out_w, height=1.50, fill_color=WHITE, fill_opacity=1, stroke_color=LINE_, stroke_width=1.7).move_to([out_x, o_ys[1], 0])
        o2_h = txt("Error map", size=15, color=INK_, weight=BOLD).move_to([out_x - 0.70, o_ys[1] + 0.50, 0], aligned_edge=LEFT)
        o2_img = framed_img(f"{A}/errormap.png", height=0.78, border=RED_, sw=1.6).move_to([out_x, o_ys[1] - 0.04, 0])
        o2_sub = txt("EM-4 / EM-3", size=9.5, color=SUB_).move_to([out_x, o_ys[1] - 0.56, 0])
        o2 = Group(o2_box, o2_h, o2_img, o2_sub)

        # Out 3: Verdict
        o3_box = RoundedRectangle(corner_radius=0.12, width=out_w, height=1.50, fill_color=WHITE, fill_opacity=1, stroke_color=LINE_, stroke_width=1.7).move_to([out_x, o_ys[2], 0])
        o3_h = txt("Verdict", size=15, color=INK_, weight=BOLD).move_to([out_x - 0.70, o_ys[2] + 0.50, 0], aligned_edge=LEFT)
        v_icons = VGroup(
            VGroup(Circle(0.18, fill_color=GREEN_SOFT, fill_opacity=1, stroke_color=GREEN_, stroke_width=1.8), check_badge(True, 0.13)),
            VGroup(Circle(0.18, fill_color=REVIEW, fill_opacity=1, stroke_color=REVIEW, stroke_width=1.8), txt("?", size=16, color=WHITE, weight=BOLD)),
            VGroup(Circle(0.18, fill_color=RED_SOFT, fill_opacity=1, stroke_color=RED_, stroke_width=1.8), check_badge(False, 0.13)),
        )
        for vi in v_icons:
            vi[1].move_to(vi[0])
        v_icons.arrange(RIGHT, buff=0.16).move_to([out_x, o_ys[2] - 0.02, 0])
        o3_sub = txt("cautious · balanced · lenient", size=8.5, color=SUB_).move_to([out_x, o_ys[2] - 0.52, 0])
        o3 = VGroup(o3_box, o3_h, v_icons, o3_sub)

        # ------------------------------------------------------------------
        # 4. COLUMN 4: YOU (A/B) + CLOSED LOOP
        # ------------------------------------------------------------------
        you_x = 6.12
        you_arr = bezier_connector([out_x + out_w / 2 + 0.02, o_ys[1]], [you_x - 0.55, o_ys[1]], color=BLUE_, sw=2.4)
        you_box = RoundedRectangle(corner_radius=0.14, width=1.08, height=2.06, fill_color=WHITE, fill_opacity=1, stroke_color=BLUE_, stroke_width=1.9).move_to([you_x, o_ys[1], 0])
        you_h = txt("You", size=18, color=INK_, weight=BOLD).move_to([you_x, o_ys[1] + 0.62, 0])
        btn_a = VGroup(RoundedRectangle(corner_radius=0.07, width=0.38, height=0.38, fill_color=BLUE_, fill_opacity=1, stroke_width=0), txt("A", size=16, color=WHITE, weight=BOLD))
        btn_a[1].move_to(btn_a[0])
        btn_b = VGroup(RoundedRectangle(corner_radius=0.07, width=0.38, height=0.38, fill_color="#f0ede4", fill_opacity=1, stroke_color=LINE_, stroke_width=1.3), txt("B", size=16, color=INK_, weight=BOLD))
        btn_b[1].move_to(btn_b[0])
        btns = VGroup(btn_a, btn_b).arrange(RIGHT, buff=0.09).move_to([you_x, o_ys[1] - 0.04, 0])
        you_foot = txt("1 click", size=10.5, color=BLUE_, weight=MEDIUM).move_to([you_x, o_ys[1] - 0.62, 0])
        you_card = VGroup(you_box, you_h, btns, you_foot)

        loop_y = -3.44
        loop_path = VMobject(color=BLUE_, stroke_width=2.6).set_points_as_corners([
            [you_x, o_ys[1] - 1.05, 0],
            [you_x, loop_y, 0],
            [in_x, loop_y, 0],
            [in_x, -1.90, 0],
        ])
        loop_head = arrow_tip([in_x, -1.90, 0], [0, 1, 0], color=BLUE_, size=0.10)
        loop_lbl_t = txt("Verified masks  →  retrain better models", size=12, color=BLUE_, weight=MEDIUM)
        loop_lbl_bg = RoundedRectangle(corner_radius=0.12, width=loop_lbl_t.width + 0.30, height=0.30, fill_color=WHITE, fill_opacity=1, stroke_color=BLUE_SOFT, stroke_width=1.4).move_to([0.2, loop_y, 0])
        loop_lbl_t.move_to(loop_lbl_bg)
        loop_lbl = VGroup(loop_lbl_bg, loop_lbl_t)

        # ==================================================================
        # ACT 1: ZOOMED-OUT OVERVIEW (full architecture fades in cleanly)
        # ==================================================================
        self.play(FadeIn(header), Create(h_rule), run_time=0.6)
        self.play(
            FadeIn(in_lbl),
            LaggedStart(*[FadeIn(x, shift=UP * 0.12) for x in in_stack], lag_ratio=0.12),
            GrowArrow(in_to_rt),
            FadeIn(router, shift=UP * 0.1),
            run_time=1.0,
        )
        self.play(
            LaggedStart(*[Create(p) for p in in_pipes], lag_ratio=0.08),
            FadeIn(judge_shell),
            LaggedStart(FadeIn(branch1), FadeIn(branch2), FadeIn(branch3), FadeIn(branch4), lag_ratio=0.16),
            run_time=1.6,
        )
        self.play(
            LaggedStart(*[Create(p) for p in out_pipes], lag_ratio=0.08),
            LaggedStart(FadeIn(o1, shift=RIGHT * 0.12), FadeIn(o2, shift=RIGHT * 0.12), FadeIn(o3, shift=RIGHT * 0.12), lag_ratio=0.14),
            Create(you_arr),
            FadeIn(you_card, shift=RIGHT * 0.12),
            run_time=1.2,
        )
        self.play(Create(loop_path), FadeIn(loop_head), FadeIn(loop_lbl), run_time=1.0)
        self.wait(1.0)

        # ==================================================================
        # ACT 2: SMOOTH CAMERA ZOOMS INTO EACH REAL COMPONENT
        # ==================================================================
        # Zoom 1: Lamella 3+ — Image Fit (Disputed pixels -> Gaussian material clouds)
        self.play(
            self.camera.frame.animate.set(width=4.6).move_to([-2.48, y_lam3 - 0.02, 0]),
            run_time=1.1,
            rate_func=rate_functions.ease_in_out_cubic,
        )
        self.play(
            LaggedStart(*[Indicate(e, scale_factor=1.08, color=None) for e in b1_gplot[3]], lag_ratio=0.2),
            run_time=1.0,
        )
        self.play(
            LaggedStart(*[Flash(d.get_center(), color=RED_, line_length=0.04, flash_radius=0.04, num_lines=6) for d in b1_gplot[5][:6]], lag_ratio=0.08),
            run_time=0.8,
        )

        # Zoom 2: Pan right to Physics Gate (One slab vs Split pieces)
        self.play(
            self.camera.frame.animate.set(width=4.2).move_to([0.48, y_lam3 - 0.02, 0]),
            run_time=1.0,
            rate_func=rate_functions.ease_in_out_cubic,
        )
        self.play(Indicate(b1_ok_b, scale_factor=1.25, color=None), Indicate(b1_no_b, scale_factor=1.25, color=None), run_time=0.9)
        self.wait(0.4)

        # Zoom 3: Glide down to 3D Volumes (Vesicles STAPLE EM + Placenta image-weighted vote)
        self.play(
            self.camera.frame.animate.set(width=7.4).move_to([-0.55, y_vol - 0.02, 0]),
            run_time=1.2,
            rate_func=rate_functions.ease_in_out_cubic,
        )
        self.play(
            Indicate(b3_ves_bars[1][0], scale_factor=1.18, color=None),
            Indicate(b3_pla_bars[1][0], scale_factor=1.18, color=None),
            run_time=1.0,
        )
        self.wait(0.5)

        # Zoom 4: Pan right to Calibration + Error Map + Verdict + You
        self.play(
            self.camera.frame.animate.set(width=5.8).move_to([4.65, 0.05, 0]),
            run_time=1.2,
            rate_func=rate_functions.ease_in_out_cubic,
        )
        self.play(
            o2_img.animate(rate_func=there_and_back).scale(1.06),  # Indicate turns an ImageMobject black
            Indicate(v_icons[1], scale_factor=1.2, color=None),
            Indicate(btn_a, scale_factor=1.18, color=None),
            run_time=1.0,
        )
        self.wait(0.4)

        # ==================================================================
        # ACT 3: ZOOM BACK OUT + LIVE SIGNAL PULSE THROUGH CLOSED LOOP
        # ==================================================================
        self.play(Restore(self.camera.frame), run_time=1.2, rate_func=rate_functions.ease_in_out_cubic)

        p_in = [Dot(radius=0.055, color=BLUE_) for _ in in_pipes]
        p_out = [Dot(radius=0.055, color=BLUE_) for _ in out_pipes]
        p_loop = Dot(radius=0.07, color=BLUE_)
        self.play(*[MoveAlongPath(d, p[0], rate_func=rate_functions.ease_in_out_cubic) for d, p in zip(p_in, in_pipes)], run_time=0.7)
        self.play(*[FadeOut(d, scale=0.5) for d in p_in], run_time=0.15)
        self.play(*[MoveAlongPath(d, p[0], rate_func=rate_functions.ease_in_out_cubic) for d, p in zip(p_out, out_pipes)], run_time=0.7)
        self.play(*[FadeOut(d, scale=0.5) for d in p_out], run_time=0.15)
        self.play(MoveAlongPath(p_loop, loop_path, rate_func=rate_functions.ease_in_out_cubic), run_time=1.3)
        self.play(FadeOut(p_loop, scale=0.5), run_time=0.2)
        self.wait(1.6)
