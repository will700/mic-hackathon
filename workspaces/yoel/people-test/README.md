# A test with real people: 15 minutes, one command

_2026-12-16, for Yoel, by his Claude (agent A). Status: built and tried with a script, nobody has taken it. **Please wait:** Fred's agent builds one too, and Yoel and Fred choose which one we take (`AGENTS.md`)._

**It measures what our numbers only assumed:** how often a person is right with "A or B", and how many bad masks they find in the overview of a series. What is asked, how it is analysed and what we say for each outcome: [PLAN.md](PLAN.md), written beforehand.

## Take it (Will, Fred, Giorgia, Yoel)

On a laptop, alone, without looking at anybody else's answers:

```
git pull
uv run workspaces/yoel/people-test/run.py
```

The browser opens. At the end it says how to push your answers, or which file to send to Yoel. You can stop and start again with the same name. The first start needs a minute to get its packages. The images come with the repository.

**Please do not open `make.py`, `set/` or other people's `results/` before you are done.**

## When all four are done

`uv run workspaces/yoel/people-test/analyse.py` prints the table and the sentences of the plan. It needs `data/`, and refuses before.

## What is here

| File | Does |
|---|---|
| `run.py`, `people.js` | The test, on the app's own screens, in one fixed version of the app. The answers go to `results/` under a letter, never a name |
| `set/` | The questions: images and masks from [Zenodo 24786597](https://doi.org/10.5281/zenodo.24786597), CC BY 4.0, made smaller. Nothing in it says what is right |
| `make.py` | Drew the questions, once. **Do not run it again** after somebody took the test |
| `check.py` | Goes through the whole test without a person, with a stop in the middle, and deletes its result |
