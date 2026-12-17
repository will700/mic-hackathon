// Made by workspaces/fred/video/build.mjs from the script note. Do not edit: change the script and run build.mjs.
window.LINES=[
 {
  "id": "s1a",
  "label": "1a",
  "title": "The four of us",
  "lines": [
   {
    "who": "Giorgia",
    "text": "Hi, I'm Giorgia.",
    "at": 0.3
   },
   {
    "who": "Fred",
    "text": "Fred.",
    "at": 1.9
   },
   {
    "who": "Will",
    "text": "Will.",
    "at": 2.8
   },
   {
    "who": "Yoel",
    "text": "Yoel.",
    "at": 3.7
   }
  ]
 },
 {
  "id": "s1b",
  "label": "1b",
  "title": "What we built",
  "lines": [
   {
    "who": "Giorgia",
    "text": "In three days, we built a tool called Grounded.",
    "at": 0.3
   }
  ]
 },
 {
  "id": "s1c",
  "label": "1c",
  "title": "The problem",
  "lines": [
   {
    "who": "Giorgia",
    "text": "We built it for three kinds of microscopy data, in 2D and 3D.",
    "at": 0.3
   },
   {
    "who": "Giorgia",
    "text": "Automated segmentation models save us labelling by hand.",
    "at": 4.5
   },
   {
    "who": "Giorgia",
    "text": "But with no ground truth, how can we trust the segmentation output?",
    "at": 8.3
   },
   {
    "who": "Giorgia",
    "text": "Here are four masks of one FIB-SEM image.",
    "at": 12.3
   },
   {
    "who": "Giorgia",
    "text": "Which one is best? It's hard to tell.",
    "at": 15.5
   }
  ]
 },
 {
  "id": "s2a",
  "label": "2a",
  "title": "The search",
  "lines": [
   {
    "who": "Fred",
    "text": "Using Valency, we reviewed forty published methods for scoring a segmentation.",
    "at": 0.3
   },
   {
    "who": "Fred",
    "text": "Then we ran over two hundred experiments, testing these methods alone and combined on our data.",
    "at": 6
   },
   {
    "who": "Fred",
    "text": "One example finding: on our 2D lamellae, image fit is the best check: it learns what each material looks like where the masks agree, then scores each mask where they differ.",
    "at": 12.6
   },
   {
    "who": "Fred",
    "text": "Another example finding: on our 3D vesicles, STAPLE, a weighted vote, works best: each mask is compared with a consensus of the others.",
    "at": 24.7
   }
  ]
 },
 {
  "id": "s2b",
  "label": "2b",
  "title": "Where to read more, and what comes out",
  "lines": [
   {
    "who": "Fred",
    "text": "For more detail on all forty, check out our GitHub.",
    "at": 0.3
   },
   {
    "who": "Fred",
    "text": "Grounded combines several checks for each kind of data, and gives a ranking, an error map and a verdict.",
    "at": 4
   }
  ]
 },
 {
  "id": "s4a",
  "label": "4a",
  "title": "Tiny mistakes: 68%",
  "lines": [
   {
    "who": "Will",
    "text": "The masks we're evaluating agree on 99% of pixels, so we're hunting tiny mistakes.",
    "at": 0.3
   },
   {
    "who": "Will",
    "text": "And only first place counts: second best scores zero.",
    "at": 7
   },
   {
    "who": "Will",
    "text": "On 37 new lamella images, it ranks the best of four masks first 68% of the time.",
    "at": 11
   }
  ]
 },
 {
  "id": "s4b",
  "label": "4b",
  "title": "What it accepts on its own",
  "lines": [
   {
    "who": "Will",
    "text": "The user picks one of three modes to suit their data: the most cautious accepted 19 of 37 masks, and all 19 were good; the most lenient accepted 28, and 26 were good.",
    "at": 0.3
   }
  ]
 },
 {
  "id": "s5c",
  "label": "5c",
  "title": "End card",
  "lines": [
   {
    "who": "Giorgia",
    "text": "So if you need to evaluate your segmentations, give it a go!",
    "at": 0.3
   }
  ]
 }
];
