# The demo for a browser

The tool as a folder of plain files that any web host can serve: no server, no login. It shows samples that the judge has judged beforehand, and it opens a visitor's own folder: the tool's own Python then runs inside their browser with [Pyodide](https://pyodide.org), and nothing is uploaded.

It needs the three data sets in `data/` ([how to get them](../../../evidence/README.md#run-it-again)).

```sh
uv run shared/app/demo/build.py
python3 -m http.server -d data/_work/demo-site 8344
```

Then open `http://127.0.0.1:8344`.

| File | Does |
|---|---|
| `build.py` | Judges the samples, puts the page and the results together, and checks that nothing private is in there |
| `demo.js` | Stands in for the tool: answers the page from the prepared files |
| `own.js`, `inside.mjs`, `inside.py` | Open a visitor's folder, and run the tool inside the browser |

**What differs from the tool:** it judges one image at a time, about 2 seconds for a lamella image. Volumes up to about 512 x 512 x 135 fit. The results are gone when the page is closed, unless you save them.
