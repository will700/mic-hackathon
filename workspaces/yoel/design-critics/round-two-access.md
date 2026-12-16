# Design critics, round two: can people use it who cannot use it the usual way?

_2026-12-16, for Yoel, with Claude as three people: keyboard only, red-green colour-blind, text at 200% or a screen reader. How tested: the real app (demo, and the sample opened as `other:Nucleus` with four named classes) in headless Chrome at 1280 x 800 and 1920 x 1080, at commit `c162741`, every finding checked twice. Status: complete, no code changed._

Almost everything can be reached and worked by keyboard, but a crack is invisible to a deuteranope, a missed mistake can only be marked with a mouse, and at 200% the focus goes behind the image.

Pictures: `data/_work/shots/critics2/access/` on Yoel's laptop. The number in front is the finding. Phone sizes were left out, as Yoel asked.

How the numbers were made:
- **Colours:** Machado 2009 at full strength, difference as CIEDE2000. Around 2 is hard to see side by side, and above 10 is clear.
- **200%:** a window of half the size, 640 x 400 and 960 x 540, as browser zoom does.
- **Tabs:** real key presses, counted.
- **Announcements:** read from the page and Chrome's accessibility tree. No real screen reader was run, so what VoiceOver or NVDA says aloud is not verified.

## Findings, the worst first

| # | Finding | Who it stops | How to see it | The smallest fix |
|---|---|---|---|---|
| 1 | **A crack looks like the lamella around it.** The fill of the two differs by 42 for normal sight, 2.5 to 3.4 for a deuteranope, and 1.3 in A and B. Platinum and vacuum, which touch, differ by 3.6 to 4.2 (2.4 in A and B). The squares of the key merge the same way, so the key does not help | Colour-blind | `img_0112`, "Mask": the vertical crack at the right of the lamella. Picture `01-crack-in-lamella` | Keep the colours and add a pattern: dots in crack, level lines in platinum. `app.js`, `draw()`: the error map already makes its stripes with one test on the pixel in the `put` loop, do the same for `k` 1 and 3. Same pattern on their `.key::before` and `.swatch`. In A and B, where a pattern would hide the image, break the border line of those two in `drawPair()`. Only for our four materials, as named classes have better colours. Not tried |
| 2 | **Drawing needs a mouse, and so does looking around.** After D, the keys Enter, Space and the arrows draw nothing, and the only button is "Cancel". Once zoomed in, arrows, Home and Page Down move nothing, in A and B and in the whole image. So "Mark a mistake it missed" cannot be done at all | Keyboard | Any question: D, then any key. Or + three times, then the arrows. Picture `02-draw` | First the arrows: in `keys` in `caseView()`, change `eye.x`, `eye.y` (or `st.x`, `st.y`) and call `place()`. With Shift in a volume, as there the arrows change the slice. Then drawing: a cross in the middle that the arrows move, Enter sets a corner, Enter on the first corner closes it. Not tried |
| 3 | **At 200% on 1280 x 800, the focus goes behind the image.** The image stays at the top and takes 249 of 400 px. Going forward, the numbered places were fully hidden in 4 of 4 images. Going back, "Neither" was hidden in 3, B in 2 and A in 1. Enter then answers something nobody sees. The page also opens with the question below the screen | 200%, with a keyboard | 640 x 400, `img_0169`, "Stop and see the result", then Shift+Tab five times: the focus is on A. Picture `03-200-percent-focus-hidden` | `style.css`, in a `max-width: 900px` block: `html:has(.case) { scroll-padding-top: calc(50vh + 60px); }`. Tried in the page: nothing hidden any more, in all 4 images, both ways |
| 4 | **After each decision the focus is gone.** It falls to the page after accept, send back, undo, and opening an image from the list. The next image opens and nothing says so. From there it is 14 tabs to A. Export loses it too, and closes its menu. The keys A, B and Y still work, which hides it from a sighted person | Keyboard, screen reader | Y on any result, then Tab. Picture `04-after-accept` | `app.js`, end of `render()`: if the focus is on `body`, put it on `.panel h2`, as `panel()` already does after an answer. In `download()` call `showNote()` in place of `queue()` |
| 5 | **The pictures say nothing.** A and B are called "Picture A" and "Picture B". The large image has no name at all. A person with a screen reader is asked which fits better, and is told nothing about either | Screen reader | Accessibility tree of any question | In `drawPair()`, name what is inside the corners: "Picture A: lamella inside the corners". The material is `theirs ? f.others : f.says`. It does not tell whose it is, so the blind test stays blind. On the canvas of `.zoom`: `role="img"` and "Image with mask 2" |
| 6 | **The border of a material is lost on grey.** 51% of the border pixels in the 20 sample images are under 3 to 1 against the grey beside them. On mid grey (128): crack 1.1, lamella 1.2, platinum 2.0, vacuum 2.6 | Colour-blind, low vision | `img_0034` as `other:Nucleus`: light blue on light grey. Picture `06-blue-line-on-grey` | `drawPair()`: first draw the same line wider in `rgb(0 0 0 / .6)`, as the white corners have |
| 7 | **The tour loses the keyboard at step 2.** "Blue is your next step. Click it.", and the focus is on the page, 21 tabs from the blue button. In step 1, Tab leaves the tip and walks through the darkened page. The tip is a dialog without a name | Keyboard, screen reader | "Take the tour", Enter, then Tab | `tourFrame()`: where a step waits for a click, focus `step.on` if it is a button or a link. Give `.tip` an `aria-labelledby` on its `h2` |
| 8 | **The browser's text size does nothing.** With the base size set from 16 to 32 px, the text stays at 14 px. The style sheet has no `rem` in it. Zooming the page does work | 200% text | Chrome, Settings, Appearance, Font size, Very large | `style.css`, `:root`: the five sizes in `rem`, such as `--t-14: .875rem` |
| 9 | **The fields for the class numbers are called "0", "1", "2".** Nothing says that they ask for a name, or which colour each one has | Screen reader | Start page, a folder, "Another object". Picture `09-number-names` | `kinds.js`, `rows()`: `aria-label="Number 2 in your masks"` on the field |
| 10 | **Tabs and choices promise arrow keys and have none.** They are marked as tabs and radio buttons, so a screen reader says to use the arrows. ArrowRight does nothing, each one is its own tab stop, and no list belongs to its tab | Screen reader, keyboard | Focus "Needs you", ArrowRight | One `keydown` for `[role="radiogroup"], [role="tablist"]` that moves the focus and clicks. `role="tabpanel"` on `#list` |
| 11 | **Which one is chosen can hardly be seen on the light pages.** White on light grey is 1.09 to 1, its line 1.14. Only a slightly heavier word is left. On the dark stage the same control is clear | Low vision | "What is in the images?". Picture `09-number-names` | `.choice button[aria-checked="true"]`: line in `var(--edge)` in place of `var(--line)` |
| 12 | **One letter decides, and it cannot be switched off.** Y, I and M settle an image from anywhere on the result. Who speaks to the computer, or types in the wrong window, sets them off. Undo is there, so this is last | Keyboard, voice control | Result of any image, Y | One switch, "Letter keys", in the mode menu, read at the top of `keys` |

Round one had none of these. No fix touches its "Must not change" list. Finding 8 in `round-two-design.md`, one red for "likely wrong" and for "crack", is the same trouble for everybody: its fix (no materials in the error map) also leaves finding 1 only in "Mask" and in A and B.

## Who can do the whole job today?

| Person | Can they? |
|---|---|
| Keyboard only | All but one thing. They answer, name, accept, send back, undo and export. They cannot mark a mistake the tool missed, or look around once zoomed in |
| Red-green colour-blind | Most of it. A or B can mostly be answered from the shape of the border. They cannot check a crack in the final mask, or tell platinum from vacuum by colour. With named classes they can do all of it |
| Text at 200% | Yes with a mouse, at both sizes, by zooming the page. With the keyboard at 1280 x 800, only half blind (finding 3) |
| Screen reader | No. They can work every control and read every result, but the one question is about a picture that has no words |

## What works well and must not change

- The focus ring: 2 px, dark on white and light on the stage, seen at every control tried.
- After an answer the focus goes to the next question. After Escape in a menu it goes back to its button. From a case back to the inbox it goes to the row they came from (read in the code).
- The error map does not need red: solid and striped, a white outline, a number. It holds in both simulations. Picture `ok-error-map`.
- The colours for named classes. The closest pair differs by 11.6 for a deuteranope and 12.2 for a protanope. Picture `ok-named-classes`.
- Accepted, sent back, right, wrong and corrected each have a sign and a word, never only a colour.
- Text contrast: the lightest grey has 4.5 to 1 or more on white and on every light fill tried. An automatic check (axe 4.10) found no contrast fault on the inbox, a question, a result, the last screen, the model page, "Connect your lab" and the docs.
- At 200% nothing is cut and nothing scrolls sideways on the inbox, a question, a result and the model page, at both sizes.
- Reduced motion is respected: no animation ran on a question or when zooming.
- "Hold to see the plain image" is a plain on and off button for the keyboard.
- The docs: a skip link, search and menu by keyboard, Escape closes the menu.

## Not checked

A real screen reader, Windows high contrast, volumes and their slices, "Connect your lab" after a key is made, and the window that chooses a folder.
