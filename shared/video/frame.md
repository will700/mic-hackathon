---
name: Grounded video
canvas: { width: 1920, height: 1080, fps: 30 }
colors:
  page: "#f7f5ef"        # every background, never plain white
  card: "#ffffff"
  border: "#dcd7c9"
  ink: "#1a1a18"         # titles, numbers, arrows
  soft: "#525252"        # the small line under a title
  stage: "#0b0b0c"       # only directly behind a microscope image
  accept: "#4f8a3a"      # the three results, and nothing else
  reject: "#c0452f"
  review: "#d9a12b"      # for borders and fills
  review-text: "#9a6b0c" # the same amber when it is a big number
  error: "#e82127"       # the error map: probably wrong here
  ours: "#3b5029"        # charts: our result
  other: "#b5aa8f"       # charts: what we compare with. Also dashed lines for what is not ours
  other-text: "#6b5f45"
  accent: "#bf882c"      # one highlight at most in a scene
materials: { platinum: "#f5a623", lamella: "#2e9e4f", crack: "#e5383b", vacuum: "#f2d21b", vesicle-or-tissue: "#28b8b0", opacity: 0.45 }
typography:
  family: Inter          # shared/app/mask_inbox/web/inter.woff2
  title: { size: 44, weight: 600, letterSpacing: "-0.02em" }
  subtitle: { size: 29, weight: 400, color: soft }
  number: { size: 84, weight: 600, letterSpacing: "-0.04em" }
  label: { size: 34, weight: 600 }
  smallest: 25
spacing: { margin: 80, gap: 40, title-to-picture: 30 }
radius: { picture: 18, card: 22, thumbnail: 6 }
shadow: "0 14px 44px rgba(60,45,20,.20)"
keep-free:
  speaker: { left: 44, bottom: 44, size: 250 }  # the round picture of whoever speaks
  captions: { bottom: 110 }                     # the words are added in the edit
motion:                    # seconds, unless it says otherwise
  ease: cubic-in-out       # everything that moves or fades. Linear only for counting, drawing by hand and drifting dashes
  scene-change: 0.3        # crossfade. The old scene starts to go 0.1 before the new one comes
  appear: 0.35             # fade in, and rise 14 to 20 px
  move: 0.6                # up to 0.75 when a picture also grows
  zoom: 0.8
  stagger: 0.35            # for the whole group, not for each thing
  count-up: 0.9
  reveal: 0.4              # colour or a result over a picture that stands still
  arrow: 0.55              # drawn from its start. What it points to appears as it arrives
  pointer: { travel: 0.6, ripple: 0.45, mark-choice: 0.15 }
  draw-by-hand: 1.25
  dashes: 40               # px a second, along the arrow
  hold-after: 0.8          # at least, once the last thing has arrived
  waiting: 0.3             # opacity of what has not been named yet
  not-chosen: 0.4          # opacity of the option that was not picked
---

# How our video clips look

_17 Dec 2026, Yoel with Claude. Source: Yoel's film for part 3, Fred's palette (`workspaces/fred/branding/palette.html`), and what Fred and Giorgia said when they watched it. Status: for every clip in the video. Fred leads the look: if he changes a value, change it here._

**The values at the top are exact. The text below says how to use them.** HyperFrames reads a file called `frame.md` by itself when it lies in the project folder. With any other tool, tell your agent: "Follow `shared/video/frame.md`."

![Six moments from the part 3 film](example.jpg)

## The idea

Somebody sees our tool for the first time, for two minutes. Show them one thing at a time, as a large picture, and let the voice explain it.

## Do

- Put one idea in a scene, with a title of two to six words. Add one small line under it only if the picture needs it.
- Make the microscope image large. It is the main thing on the screen.
- Put each scene in the middle of the page, and line the title up with the left edge of what is under it.
- Say what a colour means the first time it appears: "Red is where the mask is probably wrong".
- Keep one image through several scenes, so nobody has to find their way again.
- Bring things in when the voice names them. Then hold still, so they can be read.
- Draw what is not ours, such as a lab's microscope, with dashed lines.
- Use real data and real results. If something is sped up or replayed, say so in small text.

## Don't

- Burn the spoken words in. The edit adds the captions.
- Show a whole app screen to explain an idea. Columns, scores and file names mean nothing yet.
- Use green, amber or red for anything but a result. Charts use `ours` and `other`.
- Use the app's blue `#1d5fe0` outside pictures of the app itself.
- Put anything important in the bottom left corner or in the last 110 pixels.
- Bounce, spin, blink or fly things in from outside the picture.
- Change a number to make a picture nicer.

The material colours look like the result colours (the lamella is green too). So they belong on the microscope image only, and results on borders and numbers.

## How things move

Movement has one job: to show where to look, and what became what. The times are at the top under `motion`.

**The rules**

1. **The voice leads.** A thing appears when its word is said, at most 0.3 seconds earlier. Write down when each line starts, and count every movement from there. Then a new recording only changes that list.
2. **One movement at a time.** The next one starts when the last has nearly arrived. Two things move together only if they are the same thing, such as a mask and its error map zooming in.
3. **Things turn into each other.** The small picture from the list grows into the large one. It does not disappear and come back somewhere else.
4. **Then hold still,** for at least 0.8 seconds. No slow zoom on a picture that people have to read.
5. **Cut between scenes with a short crossfade.** No wipes, no slides, no fade to black.

**Which movement for what**

| What happens | How it moves |
|---|---|
| A title or a card comes in | Fades in and rises a little, `appear` |
| Many small pictures sort into groups | All fly at once, each starting a little later than the one before. The groups wait pale, and light up one by one as the voice names them |
| A number | Counts up while its group lights up, and ends on the real number |
| One example out of many | Its small picture grows into the middle, and the rest fades away |
| A picture and its explanation | The first stands alone for a second. The second slides out from behind it. Then the colour comes over it, `reveal` |
| Look closer | Both pictures zoom to the same place together, `zoom` |
| A choice | The pointer travels, a ring spreads at the click, the chosen one gets a green border, the other goes pale |
| Something is drawn by hand | The line follows the pointer at an even speed. It closes, what is inside changes, and the line fades last |
| A step leads to the next | The arrow draws itself, and the next card appears as it arrives |
| Something that is not ours | Comes last, dashed, with the dashes drifting slowly along the arrow |

**An example, for "Here's a mask, as well as its error map: red indicates probably wrong".** The line starts at 0:

| Time | What happens |
|---|---|
| -0.45 to 0.3 | The small picture grows into the middle |
| 0.2 to 0.5 | Its mask fades in over it, then the title "The mask" |
| 1.15 to 1.8 | The error map slides out to the right, and the mask makes room on the left |
| 1.75 to 2.15 | The red appears |
| 2.3 to 3.1 | Both zoom in together |
| 3.1 to 4.45 | Hold |

**The same ease in every tool**

```js
const at = (t, a, b) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x < .5 ? 4*x*x*x : 1 - Math.pow(-2*x + 2, 3) / 2 };  // 0 before a, 1 after b
// GSAP and HyperFrames: ease: "power2.inOut"
```

```python
def seg(t, a, b):  # for look.py, in place of the one that is there
    x = float(np.clip((t - a) / max(b - a, 1e-9), 0, 1)); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
# Manim: rate_func=rate_functions.ease_in_out_cubic, and run_time from the list at the top
```

## Copy and paste

**HTML and CSS**

```css
:root{--page:#f7f5ef;--card:#fff;--border:#dcd7c9;--ink:#1a1a18;--soft:#525252;--accept:#4f8a3a;--reject:#c0452f;--review:#d9a12b;--review-text:#9a6b0c;--error:#e82127;--ours:#3b5029;--other:#b5aa8f;--accent:#bf882c}
.title{font:600 44px Inter;letter-spacing:-.02em;color:var(--ink)} .title small{display:block;font:400 29px Inter;color:var(--soft);margin-top:6px}
.picture{border-radius:18px;overflow:hidden;background:#0b0b0c;box-shadow:0 14px 44px rgba(60,45,20,.20)}
```

**Python, for Will's clips.** In `workspaces/will/video/look.py`, these lines change the page and the result colours in every clip that uses it:

```python
PAGE, INK, TEXT, SUBTLE, LINE = (247, 245, 239), (26, 26, 24), (26, 26, 24), (82, 82, 82), (220, 215, 201)
GREEN, RED, AMBER = (79, 138, 58), (192, 69, 47), (217, 161, 43)   # results only
OURS, OTHER, ERROR = (59, 80, 41), (181, 170, 143), (232, 33, 39)  # charts, and the error map
```

Then check where `BLUE` is used in charts (that is `OURS` now) and where `RED` means the error map (that is `ERROR`).

**Manim:** `config.background_color = "#f7f5ef"`, and the same colours as hex values.

## Check before you share a clip

1. Look at stills from the start, the middle and the end at full size, and at a quarter of the size.
2. Watch it once without sound. Can you say what each scene shows, and is there only one thing to look at?
3. Put it next to `example.jpg`. Does it look like the same film?
4. Are all numbers the ones in "Get these right" in `docs/notes/2026-12-17-video-script.md`?

A working example with all of this: `workspaces/yoel/part3-film/film.html`.
