"""The shared video look (shared/video/frame.md) as hex values, for the Manim scenes and the 3D renders. look.py has the same values as RGB.
`use_frame_motion()` makes every Manim play() use frame.md's ease (cubic in-out) unless a scene names another (linear for counting)."""
PAGE, CARD, BORDER, INK, SOFT = "#f7f5ef", "#ffffff", "#dcd7c9", "#1a1a18", "#525252"
FILL = "#f0ede4"                                   # a faint fill on the page (Fred's web palette)
STAGE = "#0b0b0c"                                  # only directly behind a microscope image
ACCEPT, REJECT, REVIEW, REVIEW_TEXT = "#4f8a3a", "#c0452f", "#d9a12b", "#9a6b0c"  # the three results, and nothing else
ACCEPT_SOFT, REJECT_SOFT, REVIEW_SOFT = "#eaf0e4", "#f7e6e1", "#f8efdb"
ERROR = "#e82127"                                  # the error map
OURS, OURS_SOFT = "#3b5029", "#e9ecdf"             # charts: our result
OTHER, OTHER_TEXT = "#b5aa8f", "#6b5f45"           # charts: what we compare with (and the truth we check against)
ACCENT = "#bf882c"                                 # one highlight at most in a scene
MATERIALS = {"platinum": "#f5a623", "lamella": "#2e9e4f", "crack": "#e5383b", "vacuum": "#f2d21b", "vesicle": "#28b8b0"}
CATEGORIES = ["#3b5029", "#5d7c38", "#8fa35a", "#bf882c", "#8a5c30", "#402a19", "#b5aa8f", "#6b5f45"]  # the logo's bands and the chart greys


def use_frame_motion():
    from manim import Scene, config, rate_functions
    config.background_color = PAGE
    if getattr(Scene.play, "_frame", False):
        return
    play = Scene.play

    def frame_play(self, *a, **k):
        k.setdefault("rate_func", rate_functions.ease_in_out_cubic)
        return play(self, *a, **k)
    frame_play._frame = True
    Scene.play = frame_play
