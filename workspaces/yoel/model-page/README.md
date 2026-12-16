# Is the page "Where your models go wrong" right?

_2026-12-16, Yoel with Claude (agent F). Source: `check.py` on the 132 lamella dev images and the three given models, against the corrected masks. Status: done. All numbers:
[results.md](results.md). The page: `shared/app/mask_inbox/models.py`, method from Will (`workspaces/will/conditions/model_report.py`)._

**Without any labels the page names the right main mistake for all three models, and 14 of the 15 images it tells people to correct first are in that model's true worst fifth (luck: 3).**

| Claim on the page | Against the truth | On the page? |
|---|---|---|
| The main mistake of each model | Right for 3 of 3. Drawing the milling sequences again: model_2 100%, model_1 85%, model_3 65% | Yes |
| Images to correct first, one per scene | 14 of 15 in the true worst fifth. They hold 3.2 to 4.4 times the error of an average image. The best possible list: 3.4 to 4.4. The images the inbox doubts most: 2.7 to 3.2 | Yes |
| The reason given for each of them | The true biggest mistake in 14 of 15 | Yes |
| model_3 marks Vacuum on Background "mostly in dark parts" | True: 95 to 100% of it is in the darkest fifth of the background | Yes |
| Which model has the most mistakes | Same order as the truth: model_3, model_2, model_1 | Yes, as the order |
| **How often each model had the best mask** | **Not reliable.** At first the judge named model_2 most often, and truly it is model_1, in 87 of 132 images. With the judge of today the model is right, but the count is 52 in place of 87, and it names the truly best mask in 60 images (luck: 44) | **Dropped.** The inbox had this line, now gone |
| Glow (model_2), textured parts, frame, borders | Glow: 46% in the brightest fifth, by luck 20%. True, but not "mostly". Borders: large for every model, and no help for retraining | Left out |

- **What it misses.** It finds about 42% as many wrong pixels as there really are for model_1, 73% for model_3 and 95% for model_2. The rest is wrong in all models, so
  comparing cannot see it. The page says so in one line.
- **model_3's main mistake is in 10 images of 3 scenes.** The page says that too. It is a problem with a few samples, so it may not be there in the next batch.
- **Will's advice changed in two ways.** He ranks material and condition together, where "border" comes first for every model. We rank the kind of mistake, leave thin slivers out, and
  add the condition only if 60% of the mistake is there, in four scenes or more. And his "correct first" can name near-identical frames: model_3's 5 worst images all show one scene.
- **With answers** from a simulated perfect expert (10, 30 or 60 images) nothing on the page gets worse, and nothing gets better either.

**Which mask comes first when there are only the three model masks, as in a real lab?** Of 132 images, and luck gives 44 and 44:

| Rule | Truly best first | Truly worst first | Wrong pixels in it |
|---|---|---|---|
| The judge until 14:17 on 16 Dec (image fit) | 47 | 50 | 0.40% |
| **The judge in the app now** (one-piece masks first, then image fit) | 60 | 39 | 0.32% |
| The mask that differs least from the other two | 70 | 5 | 0.34% |

So Fred's one-piece rule helps here too. Agreement avoids the worst mask far better, but in wrong pixels the two are level (-0.02 points, -0.15 to +0.10). The 66% we quote is about finding the corrected mask
among four, which is another question. Will's E33 finds the same weakness on our own models' masks.

**Limits.** The rules were chosen while looking at these same 132 images, so this is a little optimistic. The corrected masks may have started from one of the models, which would favour that
one `[?]` organisers. Never tested: other objects, other models, and whether a model gets better after retraining on the list.

Run it: `check.py` says how. It needs a finished run of the app on `data/fibsem`. With another judge only the part on "best mask" and the comparison with the inbox change.
