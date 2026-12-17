"""Put every picture and clip for the video (and the write-up figures) into one folder, in the order of the script, with an index.

usage: python3 collect.py        ->  data/_work/video/for-edit/  (hard links, so no extra space; run again after any change)
Not in git; it leaves Will's workstation only with his yes. Yoel's screen films are on his laptop and are listed, not copied.
"""
import os, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(f"{HERE}/../../../data/_work/video"); C = f"{V}/clips"; OUT = f"{V}/for-edit"

PARTS = [
    ("1_intro", "Part 1: us, the problem, the data", [
        ("captions", "name captions for the call, transparent PNGs (Giorgia's subject and Fred's year still to fix)"),
        ("1b_name_card", "after 'we built Grounded'"), ("1c_four_masks", "four masks flick over one image"),
        ("1c_four_masks_reveal", "the corrected one is marked"), ("1c_three_datasets", "lamella, then vesicles and placenta"),
        ("data_cards", "the three datasets, the volumes turning in 3D: how many, masks each, how many have the answer"),
        ("data_candidates", "every mask we are given for one case of each dataset, the volumes in 3D")]),
    ("2_method", "Part 2: how it judges", [
        ("2a_techniques_manim", "the search (Manim): 40 papers, 219 experiments, 8 families, what each did on lamellae, the vote on vesicles, a recipe per object, one judge"),
        ("2a_judge_v7", "judge v7 as it is: one rule per object, each giving an order, an error map and a verdict"),
        ("2a_judge_architecture_manim", "judge v7 zoomed-out architecture + smooth camera zooms into each component (Manim): 4 real branches, Gaussian clouds, 1-piece gate, 3D STAPLE & image-weighted vote, error map, closed loop"),
        ("2a_judge_inside", "judge v7 on a lamella, step by step (Manim): learn the materials, score where masks differ, one piece, order, verdict curve, error map"),
        ("2a_judge_volumes", "judge v7 on volumes (Manim, 3D): vesicle vote that learns whom to trust, placenta weights and copies, one or two masks"),
        ("2a_techniques", "older version: the 40 techniques as named cards (wordy)"),
        ("2a_experiments_timeline", "219 experiments over three days"), ("2a_dropped", "what we tried and dropped"),
        ("2a_one_piece", "a lamella is one piece"), ("2b_error_map", "the error map, then where it really was wrong")]),
    ("3_tool", "Part 3: the tool (Yoel's films are the main picture)", [
        ("3_folder_sorted", "132 dev images sorted: accepted, to a person, sent back")]),
    ("4_results", "Part 4: results", [
        ("4_scores_explained", "what our numbers mean: corrected mask first (luck 1 in 4); our order against the true order (0 luck, 1 the same)"),
        ("4_judge_progress", "how the judge grew: Night 1 -> v5 -> v6 -> v7 on each object, and 68% on 37 new lamella images"),
        ("4a_tiny_diff", "the few pixels that differ"), ("4a_68_vs_25", "68% against guessing 25%"),
        ("4b_dial", "cautious, balanced, lenient"), ("4b_3d_order", "3D order 0.98 and 0.96"), ("4c_retrain", "5.5% to 3.1% against 3.8%"),
        ("../beauty_vesicles_white", "3D: vesicles rising out of the tomogram"), ("../beauty_placenta_white", "3D: placenta block")]),
    ("5_end", "Part 5: why it matters", [
        ("5a_loop", "the whole loop"), ("5b_install", "one command, then the tool opens"), ("5c_end_card", "logo, link, QR code")]),
    ("figures", "Stills for the write-up (PNG, 1920 x 1080)", [
        ("fig_judge_v7", "judge v7, one rule per object, with explanations (for the methods section)"),
        ("2a_judge_architecture_manim", "judge v7 zoomed-out 4-branch architecture (images over words)"),
        ("2a_judge_zoom_1_gaussian", "zoom-in: Lamella 3+ disputed pixels -> Gaussian material clouds"),
        ("2a_judge_zoom_2_physics", "zoom-in: Lamella 3+ 1-piece physics gate"),
        ("2a_judge_zoom_3_3d_volumes", "zoom-in: 3D volumes (Vesicles STAPLE EM & Placenta image-weighted vote)"),
        ("2a_judge_zoom_4_outputs", "zoom-in: Error map, Verdict & You (1 click)"),
        ("data_cards", ""), ("data_candidates", ""),
        ("4_scores_explained", ""), ("4_judge_progress", ""), ("4a_68_vs_25", ""), ("4b_dial", ""), ("4b_3d_order", ""), ("4c_retrain", ""), ("../experiments_timeline_white", "")]),
]


def seconds(p):
    try:
        return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    except ValueError:
        return 0.0


def link(src, dst):
    if os.path.exists(dst): os.remove(dst)
    try: os.link(src, dst)
    except OSError: shutil.copy2(src, dst)


shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
lines = ["# Everything for the video, in the order of the script", "",
         "Made by `workspaces/will/video/collect.py` (run it again after any change). Script: `docs/notes/2026-12-17-video-script.md`.",
         "Yoel's screen films for part 3 and 5 are on his laptop (`data/_work/films/`: `yoel-part3.mp4`, `loop-short-quiet-4k.mp4`, `loop-quiet-4k.mp4`).", ""]
for folder, title, items in PARTS:
    os.makedirs(f"{OUT}/{folder}"); lines += [f"## {folder}: {title}", ""]
    for n, (name, what) in enumerate(items, 1):
        if name == "captions":
            shutil.copytree(f"{C}/captions", f"{OUT}/{folder}/captions"); lines.append(f"- `captions/`: {what}"); continue
        base = os.path.basename(name)
        if folder == "figures":
            src = f"{C}/{name}.png"; dst = f"{OUT}/{folder}/{base}.png"; link(src, dst); lines.append(f"- `{base}.png`" + (f": {what}" if what else "")); continue
        src = f"{C}/{name}.mp4"; dst = f"{OUT}/{folder}/{n:02d}_{base}.mp4"; link(src, dst)
        lines.append(f"- `{n:02d}_{base}.mp4` ({seconds(src):.0f} s): {what}")
    lines.append("")
open(f"{OUT}/INDEX.md", "w").write("\n".join(lines))
print(f"{OUT}\n" + "\n".join(lines))
