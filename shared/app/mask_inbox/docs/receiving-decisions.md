# Receiving decisions

There are two ways to hear of a decision. They tell the same, so choose by where your software runs.

| Way | Good when |
|---|---|
| **The tool calls your address** | Your software runs all the time, and the computer with the tool can reach it. This page from the top |
| **Your software asks** | It runs on a cluster or behind a firewall, or you want the shortest program. [Ask instead](receiving-decisions.md#ask-instead) |

For the first way you write a small program, the receiver. The tool calls it each time something about an image changes.

The messages follow [Standard Webhooks](https://www.standardwebhooks.com), so you can also use one of its libraries, or software that knows it. All web calls are described in [openapi.json](openapi.json), in the OpenAPI format.

## Try it

The tool signs each message with a secret that only you and it know. Make one, and keep it in a file:

```sh
uv run python -c "import base64, secrets; open('secret.txt', 'w').write('whsec_' + base64.b64encode(secrets.token_bytes(32)).decode())"
```

Save this as `receiver.py`. It is complete, and needs nothing but Python 3.

```python receiver.py
import base64, hashlib, hmac, json, pathlib, time
from http.server import BaseHTTPRequestHandler, HTTPServer

KEY = base64.b64decode(pathlib.Path("secret.txt").read_text().strip().removeprefix("whsec_"))
FILE = pathlib.Path("last_messages.json")  # the newest message about each case, kept on disk
NEW = FILE.with_suffix(".new")
last = json.loads(FILE.read_text()) if FILE.exists() else {}

def act(message):
    """Your own work goes here. Doing it twice must do no harm."""
    what = message["mask"] or message["next_step"] or ""
    print(message["case"], "version", message["version"], message["outcome"], what, flush=True)

def genuine(headers, body):
    """Is it signed with our secret, and not older than five minutes? Otherwise anybody could send us decisions."""
    sent = headers.get("webhook-timestamp", "")
    signed = f"{headers.get('webhook-id', '')}.{sent}.".encode() + body
    good = b"v1," + base64.b64encode(hmac.new(KEY, signed, hashlib.sha256).digest())
    given = headers.get("webhook-signature", "").encode().split(b" ")  # two for a day, after you made a new secret
    return sent.isdecimal() and abs(time.time() - int(sent)) < 300 and any(hmac.compare_digest(good, g) for g in given)

class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        if not genuine(self.headers, body):
            self.send_response(401)
            self.end_headers()
            return
        message = json.loads(body)
        case = message["case"]
        if message["event"] == "test":
            print("A test message arrived", flush=True)
        # Act only on a newer version. Anything else is a repeat, or out of date
        elif case not in last or message["version"] > last[case]["version"]:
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

In a second terminal, start the tool on the sample images, with the address of the receiver and the same secret:

```sh
maskcheck sample my-images
MASKCHECK_WEBHOOK_SECRET="$(cat secret.txt)" maskcheck serve my-images --object lamella --port 8321 --notify "http://127.0.0.1:9000/decisions"
```

On Windows:

```powershell
maskcheck sample my-images
$env:MASKCHECK_WEBHOOK_SECRET = Get-Content secret.txt
maskcheck serve my-images --object lamella --port 8321 --notify "http://127.0.0.1:9000/decisions"
```

Without `MASKCHECK_WEBHOOK_SECRET` the tool makes a secret itself. You can also set the address while the tool is running: click "Connect your lab" under the list of images. That page shows the secret once, for you to copy.

The receiver prints one line for each of the 20 images. Decide about one in the inbox, and the next version arrives.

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

Three headers come with it, as Standard Webhooks says:

| Header | Holds |
|---|---|
| `webhook-id` | The name of this message. It is the same each time the message is sent again, and the next version has another one |
| `webhook-timestamp` | When it was sent this time, in seconds since 1970 |
| `webhook-signature` | `v1,` and the HMAC-SHA256 of `id.timestamp.body`, in base64. There can be two, with a space between them |

Check the signature on the body as it came, before you read the JSON.

## The test message

"Send a test message" on the page "Connect your lab" sends this, and shows what your receiver answered:

```json test
{
  "event": "test",
  "case": null,
  "version": 0,
  "files": null,
  "outcome": null,
  "mask": null,
  "decided_by": null,
  "next_step": null,
  "corrected": null,
  "mode": null,
  "why": "A test of the connection. This is not a decision.",
  "placeholder_scores": true
}
```

It is about no case and has no outcome, so it is never a decision. Answer it with a status from 200 to 299, and do nothing else. It is sent once, only when somebody presses the button.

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

- **The same message can come twice,** for example when your answer got lost. You know it by `case` and `version`, or by its `webhook-id`.
- **You only get the newest.** If a decision changes before you heard of it, the older message is not sent, and its number is missing.
- **Compare `files`** with the answer to your last upload. If they differ, the message is about files you have replaced since, and another one follows.
- **Before a step you cannot undo, [ask](sending-images.md#ask-about-a-case) what holds now.** A message can be late.
- **Do not delete `messages.jsonl`** in the results folder. The versions would start again at 1, and your receiver would take new messages for old ones. If you change the folder on the page "Connect your lab", they go on in the new one.

## When your receiver is down

Nothing is lost. The tool sends the same message again after 1 second, then 2, then 4, up to about once a minute, until it arrives. The page shows that your address does not answer. The terminal says it once when it starts, and once when your address takes decisions again. This also holds when the tool is stopped and started again in between.

- **Answer within 20 seconds, with any status from 200 to 299.** If your work takes longer, save the message, answer, and do the work after that.
- **Answer 2xx also to a message you cannot use.** Otherwise it comes again for ever, and the page names it. The other cases do not wait for it.
- **If your own work fails, do not answer,** or answer with an error. The message then comes again. The receiver above does this: an error in `act` ends the call without an answer.
- **A redirect does not count** as an answer.
- **To ask for a pause,** answer with an error and the header `Retry-After`. The tool waits at least that long, up to a day. After status 429, 502, 503 or 504 it sends no other message meanwhile.
- **To end it, answer 410.** The tool then sends nothing more, and the page says so. The messages wait. It starts again when a test message arrives, when the address is saved again, or when the tool is started again.

## Your address

- **If the receiver runs on another computer than the tool,** write `"0.0.0.0"` instead of `"127.0.0.1"` in its last line. Then other computers can reach it.
- **On a real system, use HTTPS,** or the decisions can be read on the way. The signature only proves who sent them.
- **If a web server in front of your receiver asks for a name and password,** put them in the address: `https://name:password@lab.example/decisions`. A key in the address also works: `https://lab.example/decisions?key=...`.
- **Each address has its own secret.** "New signing secret" on the page makes another one. For a day the messages carry both signatures, so you can change it without missing one. With `MASKCHECK_WEBHOOK_SECRET` the tool uses yours, and you change it there.
- **Set it on the page or with `--notify`.** On the page it is kept for the next start, in a file of your own account and not in the results folder. The same file holds the secret. An address after `--notify` wins, is not kept, and cannot be changed on the page.
- **Only its start is ever shown,** as the rest may hold a secret.
- **A new address** gets what was not delivered yet and everything after that. It does not get what the old address already had. If a message is on its way while you change the address, the old one may still get it. If it confirms it, the new one does not.
- **The old address hears nothing more,** also not when a decision it got is changed later. So let its software stop first.
- **Without an address** ("Stop sending" on the page) the messages wait. The next address gets the newest one about each image.
- **If you set an address on results you already have,** you get one message for each image.

## Ask instead

Nothing has to reach your software for this, and you need no address and no signing secret. `GET /decisions` gives the newest [message](receiving-decisions.md#the-message) about each image:

```sh
curl "http://127.0.0.1:8321/decisions?after=0"
```

The answer holds `decisions`, the oldest first, and `next`. Send `next` as `after` the next time, and you get only what came since. If `more` is `true`, ask again at once. A message can come twice, and none is ever missed, also when the tool was started again in between. An image with new files that are not judged yet is left out until they are.

This sends images, waits for each decision and goes on. From another computer, put in its address and [your key](sending-images.md#from-another-computer).

```python ask.py
import json, pathlib, time, urllib.error, urllib.request

TOOL = "http://127.0.0.1:8321"
KEY = ""  # not needed on the same computer

def call(path, body=None, kind="text/plain"):
    headers = {"Authorization": "Bearer " + KEY, "Content-Type": kind}
    while True:
        try:
            with urllib.request.urlopen(urllib.request.Request(TOOL + path, body, headers), timeout=120) as answer:
                return json.load(answer)
        except urllib.error.HTTPError as e:
            if e.code < 429:
                raise SystemExit(e.read().decode())  # it says what is wrong
        except OSError:
            pass  # no answer, for example as the tool is being started again
        print("The tool does not answer now. Trying again.", flush=True)
        time.sleep(5)

def send(case, files):
    body = f'--edge-of-file\r\nContent-Disposition: form-data; name="case"\r\n\r\n{case}\r\n'.encode()
    for name, path in files.items():
        body += f'--edge-of-file\r\nContent-Disposition: form-data; name="{name}"; filename="file.tif"\r\n\r\n'.encode()
        body += pathlib.Path(path).read_bytes() + b"\r\n"
    return call("/cases", body + b"--edge-of-file--\r\n", "multipart/form-data; boundary=edge-of-file")

# Send all images, and remember which files each decision must be about
waiting = {}
for case in ["grid9"]:
    waiting[case] = send(case, {"image": "my-images/images/img_0159.tif",
                                "model_1": "my-images/masks/model_1/img_0159.tif",
                                "model_2": "my-images/masks/model_2/img_0159.tif",
                                "model_3": "my-images/masks/model_3/img_0159.tif"})["files"]

# Ask until each one is decided. A person may have to look first
after = "0"
while waiting:
    news = call("/decisions?after=" + after)
    for d in news["decisions"]:
        if waiting.get(d["case"]) != d["files"]:
            continue  # about other files than yours
        if d["event"] == "needs_person":
            print(d["case"], "waits for a person", flush=True)
        else:
            print(d["case"], d["outcome"], d["mask"] or d["next_step"] or "", flush=True)  # your next step goes here
            del waiting[d["case"]]
    after = news["next"]
    if waiting and not news["more"]:
        time.sleep(5)
```

```sh
uv run ask.py
```

```text output
grid9 accept model_1
```

To ask about one image, use [`GET /cases/` and its name](sending-images.md#ask-about-a-case).

You do not need either way if you only want a table. The same facts are in [`decisions.csv`](reading-the-results.md#decisionscsv), without the versions.
