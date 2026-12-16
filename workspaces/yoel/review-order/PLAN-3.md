# Plan, round 3: does a better question get better answers? (written before any answer was collected)

_2026-12-16, Yoel with Claude. Status: fixed before the run. Why: round 2 showed that the expert's error rate matters more than any order._

- **Today's question:** the place is outlined, "Platinum or Background, or something else?".
- **New question:** the same close-up twice, once as the mask under review has it and once as the other masks have it there, called A and B in random order. "Which one fits the image better?" It does not say which is which, so
  it keeps the decision that the app does not say what the mask shows.
- **Places:** 120 sure places where the other masks agree on one answer (lamella dev images, any of the 3 models under review), half of them real mistakes and half false alarms, so guessing or always saying the same thing scores 50%.
  At most 6 from one milling sequence of each half, as far as that gives 60.
- **Simulated experts:** 2 Claude agents for each question type, 60 places each, the same places for both types, shuffled, no file names or scores. All see the same three example images.
- **Measure:** share of right choices (real mistake: the others' answer; false alarm: the mask's answer; "something else", "neither" and "not sure" count as not right). Difference with 95% interval, redrawing sequences.
- **Win:** the interval is above 0. Agents are not people: a win says the new question is worth building and trying on one of us, not that it works for experts.
