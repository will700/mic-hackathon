# Receiving decisions

The tool calls your web address each time something about an image changes. You write a small program, the receiver, that listens there.

## Try it

Save this as `receiver.py`. It is complete, and needs nothing but Python 3.

```python receiver.py
import json, pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer

FILE = pathlib.Path("last_messages.json")  # the newest message about each case, kept on disk
NEW = FILE.with_suffix(".new")
last = json.loads(FILE.read_text()) if FILE.exists() else {}

def act(message):
    """Your own work goes here. Doing it twice must do no harm."""
    what = message["mask"] or message["next_step"] or ""
    print(message["case"], "version", message["version"], message["outcome"], what, flush=True)

class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        message = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        case = message["case"]
        # Act only on a newer version. Anything else is a repeat, or out of date
        if case not in last or message["version"] > last[case]["version"]:
            act(message)
            last[case] = message
            NEW.write_text(json.dumps(last))
            NEW.replace(FILE)  # so the file is never half written
        self.send_response(204)  # "I have it." Without this, the tool sends it again
        self.end_headers()

HTTPServer(("127.0.0.1", 9000), Receiver).serve_forever()
```

Start it, and leave it running:

```sh
uv run receiver.py
```

In a second terminal, start the tool on the sample images, with the address of the receiver:

```sh
maskcheck sample my-images
maskcheck serve my-images --object lamella --port 8321 --notify "http://127.0.0.1:9000/decisions"
```

The receiver prints one line for each of the six images. Decide about one in the inbox, and the next version arrives.

```text output
img_0022 version 1 review
img_0159 version 1 accept model_1
```

## The message

An HTTP `POST` with JSON:

```json message
{
  "event": "decided",
  "case": "img_0159",
  "version": 1,
  "files": "93bc1e4d16c0",
  "outcome": "accept",
  "mask": "model_1",
  "decided_by": "tool",
  "next_step": null,
  "corrected": null,
  "mode": "balanced",
  "why": "The best mask scores above the limit of this mode.",
  "placeholder_scores": false
}
```

| Field | Values |
|---|---|
| `event` | `needs_person`: it waits for a person, so you could send a chat message. `decided`: it is settled |
| `case` | The name of the image, as you sent it |
| `version` | It goes up with each message about a case. **The highest version counts**. Some numbers can be missing |
| `files` | Which files the decision is about. The [answer to your upload](sending-images.md#send-a-case) held the same word |
| `outcome` | `accept`, `reject`, or `review` while it waits for a person |
| `mask` | After `accept`: the model whose mask to use. Otherwise null |
| `decided_by` | `tool` or `person`. Null while it waits |
| `next_step` | After `reject` by a person: `image again` or `segment again`. Null if the tool sent it back, as it cannot tell which |
| `corrected` | Null, or `{"places": 2, "pixels": 7674}` if a person corrected the mask. Then [fetch the corrected one](sending-images.md#ask-about-a-case) |
| `mode` | How often the tool asks: `cautious`, `balanced` or `lenient` |
| `why` | One sentence for people. The words can change, so do not let a program depend on them |
| `placeholder_scores` | `true`: the judge is not [marked as real](writing-a-judge.md#mark-it-as-real), so do not act on this |

## What to do with each outcome

| Outcome | Next step | Your software |
|---|---|---|
| `accept` | null | Uses the mask of `mask`, or the corrected one if `corrected` is not null |
| `review` | null | Waits, and perhaps tells a person |
| `reject` | `image again` | Takes a new image, makes masks and [sends both](sending-images.md#after-a-decision-image-again) with the same name |
| `reject` | `segment again` | Makes new masks and [sends those](sending-images.md#after-a-decision-segment-again) with the same name |
| `reject` | null | Asks a person which of the two it is, or follows your own rule |

## Versions and repeats

A decision is not always the last word. A person can change it, and new files are judged again. Each time, a message with the next version comes. So act on the newest version, and be ready to undo what you did for an older one.

- **The same message can come twice,** for example when your answer got lost. You know it by `case` and `version`.
- **You only get the newest.** If a decision changes before you heard of it, the older message is not sent, and its number is missing.
- **Compare `files`** with the answer to your last upload. If they differ, the message is about files you have replaced since, and another one follows.
- **Before a step you cannot undo, [ask](sending-images.md#ask-about-a-case) what holds now.** A message can be late.
- **Do not delete `messages.jsonl`** in the results folder. The versions would start again at 1, and your receiver would take new messages for old ones.

## When your receiver is down

Nothing is lost. The tool sends the same message again after 1 second, then 2, then 4, up to once a minute, until it arrives. The page shows that your address does not answer. This also holds when the tool is stopped and started again in between.

- **Answer within 10 seconds, with any status from 200 to 299.** If your work takes longer, save the message, answer, and do the work after that.
- **Answer 2xx also to a message you cannot use.** Otherwise it comes again for ever, and the page names it. The other cases do not wait for it.
- **If your own work fails, do not answer,** or answer with an error. The message then comes again. The receiver above does this: an error in `act` ends the call without an answer.
- **A redirect does not count** as an answer.

## Your address

- **If the receiver runs on another computer than the tool,** write `"0.0.0.0"` instead of `"127.0.0.1"` in its last line. Then other computers can reach it.
- **On a real system, use HTTPS** and put a secret in the address, so that nobody else can send you decisions: `--notify "https://lab.example/decisions?key=..."`. Your receiver must check it: the standard library gives it as `self.path`. A name and password also work: `https://name:password@lab.example/decisions`.
- **A new address** gets what was not delivered yet and everything after that. It does not get what the old address already had.
- **If you add `--notify` to results you already have,** you get one message for each image.

You do not have to receive messages. The same facts are in [`decisions.csv`](reading-the-results.md#decisionscsv), without the versions.
