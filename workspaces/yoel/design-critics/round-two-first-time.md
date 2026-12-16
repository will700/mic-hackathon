# Design critics, round two: somebody who sees the app for the first time

_2026-12-16, for Yoel, by Claude as critic. How tested: headless Chrome at 1440 x 900, first the public demo (the build of 16:49), then the app on its 20 sample images (commit `e8d97ba`), each finding seen at least twice. Status: complete, nothing fixed yet._

The two minutes half worked: a judge learns what the tool does and likes the A or B question, but leaves without knowing how it decides or how often it is right, and a person in a hurry meets two screens that can mislead them.

## Two minutes as a hackathon judge

Written down before looking again, word for word:

> "It checks outlines that a computer model drew on microscope images, when nobody has the correct outline. It is for people in a lab who have many images and several models. It sorts every image into three piles: use it, look at it, throw it back. In the demo it looked at 19 images and left 7 for me. For those 7 it does not ask 'is this mask good?'. It shows me two versions of one small spot, A and B, and I pick. My picks then fix the mask. That last part is what I would tell a colleague: you only look at the few spots where the models disagree.
> 
> What is new? I think it is that it works without the right answer. But I had to take that from the title. Nothing I saw told me how it knows, or how often it is right. It accepted 11 masks and I do not know if those 11 are good.
> 
> Where I got lost: I answered place 1, 2 and 3 of 3, and then the page said that 2 places are not checked yet. I thought I was done. Then it showed me mask 2, next to '35 of 100, how sure the tool is that mask 1 is good'. I did not know which mask I was about to accept. On the first page the mask also has yellow and orange parts that nobody explains.
> 
> What I never found: how well it does, how it decides, and what happens after I accept. I did not open the tour, the docs, 'Where your models go wrong', the vesicles or the placenta."

## Findings, the worst first

"Demo" is the public demo, "app" is the sample in the app. Pictures are in `data/_work/shots/critics2/first-time/` on Yoel's laptop.

| | Finding | How to see it | Why it matters | The smallest change | Where |
|---|---|---|---|---|---|
| 1 | **Red means two things on the error map.** "Likely wrong" and "Crack" are nearly the same red, in the picture and side by side in the key | App, `img_0112`, Error map. Also `img_0096`. Pictures `v_crack2`, `h96f` | The page says "wrong in 2 places, shown in red". The eye goes to a tall red bar, and that is a crack the mask found. A person takes a right crack for a mistake, or a mistake for a crack | On the error map only, draw cracks in violet, in the picture and in the key. Correct the comment, which says the map shows no material colours | `style.css` lines 35 and 41, `CLASS_RGB` and `.keys` in `app.js` |
| 2 | **"Nothing stands out, so look for yourself" stands above 4 places to look at,** and the first button is "Accept mask 1" | App, open `img_0096`. Picture `h96a` | The score is 51 of 100. A person in a hurry reads "nothing", presses Y and is done. The four places are useful: after I answered them, one model fitted 0 of 4 | If there are less clear places: heading **"No clear mistake, but 4 places to check"**, with the blue button "Check 4 less clear places" above Accept. The list says **"No clear mistake. Check 4 places."** Keep today's words for an image with no places | `conclusion()` and `.foot` in `app.js` |
| 3 | **The pages never say how often the tool is right, or how it decides.** The first page says it "accepts the good ones". The honest numbers are only in Docs, "What it cannot do" | Demo, from the first page to the list Accepted. It says only "The best mask is used." | It is the first question of a judge, and the first page promises more than the docs do | First page: **"This tool accepts the masks that look good, sends back the bad ones and asks you about the rest. It compares the masks with each other and with the image."** Below the buttons: **"Tested on 132 lamella images with a known answer: it settled most of them alone, and about 4 in 100 of the masks it accepted were bad. With other models it does worse."** Link the last sentence to What it cannot do | `WHAT` in `app.js`, `start` in `demo.js` |
| 4 | **The reason for sending an image back reads like praise.** "The best mask is the same as the others in 96.3% of its pixels. Of the masks we tested with that much agreement, 4 in 100 were good." | Demo, Sent back, `img_0034`. App, Sent back, `img_0034` and `img_0084` (98.0%). Picture `a13` | 98% the same sounds excellent. The reader thinks that the tool made a mistake | Say the difference: **"The best mask differs from the others in 3.7% of its pixels. Of the masks we tested that differed as much, 4 in 100 were good."** Only the sentence changes, no number | `why` in `judge/__init__.py`, line 79. Will should know |
| 5 | **After "Place 3 of 3" come 2 more places.** The page has changed to another mask, and the score still speaks about the first one | Demo, `img_0147`, answer A, B, B. It says "Mask 2, with your corrections", "2 places are not checked yet", "35 of 100. How sure the tool is that mask 1 is good". Picture `a8` | I thought I was done. I did not know why there was more, or which mask I would accept | When the mask has changed: **"Your answers fit mask 2 better than mask 1, so you see mask 2 now. It has 2 places of its own to check."** Hide the score then, as it is about a mask that is not shown | `was` and `yet` in `conclusion()`, `ranking()` |
| 6 | **"Take the tour" on the demo's first page deletes your answers** and does not ask. "Start again" does the same and asks first | Demo: settle one lamella image, press About, then "Take the tour". 6 images that need you are 7 again | A judge who tries first and takes the tour second loses their work and is not told | Ask the question of "Start again" here too, if there are answers: **"Forget your answers about these images and start again?"** | `sample` in `CALLS`, `demo.js` line 140 |
| 7 | **"Draw it myself" hides both masks.** The page says "Draw around the mistake" on a plain image. If you draw beside the place, the result says "You said a mix", which you did not | App, `img_0022` or `img_0169`, press D. Pictures `v_draw1`, `v_draw4` | You cannot go round a mistake that you cannot see. "Mark a mistake it missed" does it right: it shows the mask, with a switch to the image | Show the mask here as well, with the same switch. For a place that stays open after a drawing: **"You drew somewhere else. This place is still open."** | `#own` and line 751 in `app.js`, "Your answers" |
| 8 | **"Mask 1 comes closest to what you saw" when it is the only mask and fits 1 of 6 answers** | Demo, Vesicles, `CryoET009`, answer 1, 1, 1, 0, 1, 1. Picture `v_ves1` | The heading is what people read, and it sounds like a yes. The line above the buttons says the opposite | For one mask: **"Mask 1 is wrong in 5 of the 6 places you checked"** | `conclusion()`, line 693 |
| 9 | **"The model with the most mistakes comes first" looks untrue.** `model_3`, "Too few mistakes found to say where it goes wrong", stands above `model_1`, wrong in 7 of 19 images | Demo, Where your models go wrong. Picture `a15` | The order counts pixels, the text counts images. The reader sees a contradiction and trusts the page less | **"The model with the largest wrong area comes first."** For `model_3`: **"Its mistakes are large, but in too few images to see a pattern."** Use the second sentence only where it is true | `models.js`, `about()` in `models.py` |
| 10 | **Two counts of the same thing.** "8 less clear places are left" beside "Check 6 less clear places". On vesicles 18 and 6 | App, `img_0059`: Not sure twice, then mark a mistake. Demo, `CryoET009`. Pictures `v_legend`, `d_ves_done` | You do six and the page is not finished. You wonder what happened to the rest | On the button: **"Check the next 6 of 8"** | `.foot` in `app.js` |
| 11 | **Colours without a name.** Draw a crack on a mask that had none: the new red is not in the key. The mask on the first page has yellow and orange, and the key names only green and red | App, `img_0059`, mark a mistake, press 3. First page of both. Pictures `v_legend`, `g1` | On the first page it is the very first picture of a mask that a judge sees | Put materials from corrections in the key. First page, one more line: **"Yellow and orange: empty space, and a protective layer."** | `has()` at line 586 in `app.js`, `WHAT` |
| 12 | **On a volume you cannot say that both are wrong.** There is A, B and "Not sure" | Demo, Placenta, `WL009`, place 1. The place fills nearly the whole picture. Picture `d_pla_check` | With many small borders, both are wrong somewhere. "Which fits better" still has an answer, but a careful person gets stuck | Rename the third answer on volumes: **"Not sure, or both are wrong"** | line 745 in `app.js` |

**The three to do before the video:** 1, 2 and 3. Findings 3, 4, 8, 9 and 12 are only words.

## Is it understood?

- **A or B:** yes, at once, without the tour. The white corners and "They differ only between the white corners" do the work.
- **Corrections:** yes on lamellae. "Was background, now lamella. Put back" is the clearest line in the app.
- **"Nothing stands out, so look for yourself":** no, see 2.
- **"Where your models go wrong":** the point is understood from the pictures. The order is not, see 9.
- **What happened to my work:** yes. The message at the top, Undo and "You are done" answer it. The exception is 6.

## Must not change

- The question screen: two pictures, two large answers, keys A and B, and "Undo answer" below.
- The tour: six steps, done with real answers, and it ends on the results.
- Accept is never blue before anything is answered (decided in round one). Finding 2 keeps to it.
- "You were not sure", with a blue button back to the open places.
- The three lists with their large counts, the second names in brackets and the four columns (decided by Yoel on 15 Dec).
- "Mark a mistake it missed": draw, name the material, see it change.
- "More mistakes can slip through" under the mode Lenient.
- "A mistake that all models make does not show here" on the page about models.
- The docs page "What it cannot do". It is honest, and finding 3 only asks to bring two of its numbers forward.

## Looked like a fault and is not

- The card of the tour seemed to cover answer A. It was still sliding to its place when the picture was taken.
- The install command in the docs fails for outsiders, as the repository is private. Known: find 17 in `stranger-loop.md`.

## Not tested

A phone, a real folder, Export, "Connect your lab", and a mouse in place of a script. The demo was older than three changes to the app of this afternoon, so build it again before judging its first page.
