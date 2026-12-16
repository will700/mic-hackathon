# Sending images

Your lab's software can hand each new image to the tool, and get the decision back. There are two ways in: a web call, or files in a folder. Both end in the same inbox.

In the web call, an image together with its masks is called a **case**. All calls are described in [openapi.json](openapi.json), in the OpenAPI format, which many programs can read.

## Start the tool

The examples use the sample images. The first line copies them to a new folder.

```sh
maskcheck sample my-images
maskcheck serve cases --object lamella --port 8321
```

This opens the inbox and waits for images. `cases` is the folder where they are kept. It is made if it is not there. Use an empty folder, or one with the folders `images` and `masks`. To be told each decision, add `--notify` and [your own address](receiving-decisions.md). On a computer without a screen, add `--no-browser`.

Leave it running, and open a second terminal for the next steps.

You can also start the tool without `serve`, and click "Connect your lab" on the page. That page shows the address to send to, an example to copy, and when the last image came in.

## Send a case

```sh
curl http://127.0.0.1:8321/cases \
  -F case=grid3 \
  -F image=@my-images/images/img_0022.tif \
  -F model_1=@my-images/masks/model_1/img_0022.tif \
  -F model_2=@my-images/masks/model_2/img_0022.tif
```

**On Windows,** write `curl.exe` for `curl`, here and below, and put each command on one line, without the `\`.

The answer comes at once, with status 202. The decision comes later, as a person may have to look first.

```json answer
{"case": "grid3", "files": "00832dcffe75", "judging": true}
```

`files` stands for exactly these files. Each [message](receiving-decisions.md) about the case holds it too, so you know which upload a decision is about. `judging` is `false` if the tool keeps the case but is not at work, for example because somebody paused it.

| Field | Holds |
|---|---|
| `case` | The name of the case. Without it, the image's file name is used, if that ends in `.tif` |
| `image` | The image file |
| Any other name | A mask file. The field's name is the name of the model |

The files must be TIFF and follow the rules in [Your folder](your-folder.md#the-files).

## After a decision: image again

Send the same name with a new image and new masks, in one call. This replaces everything the case had.

```sh
curl http://127.0.0.1:8321/cases \
  -F case=grid3 \
  -F image=@my-images/images/img_0096.tif \
  -F model_1=@my-images/masks/model_1/img_0096.tif
```

## After a decision: segment again

Send the name and only masks. The image stays. A model with a new name is added, one with a known name is replaced.

```sh
curl http://127.0.0.1:8321/cases \
  -F case=grid3 \
  -F model_3=@my-images/masks/model_3/img_0096.tif
```

Send masks that are really new. The tool never accepts a mask that a person turned down: if it still finds an old one the best, a person decides again.

The case is then judged again, and you get a new message about it. Nothing you sent is deleted: old files move to `cases/replaced`.

## Ask about a case

Before a step that you cannot undo, ask what holds at this moment. A message can always be late.

```sh
curl http://127.0.0.1:8321/cases/grid3
```

The answer is the newest [message](receiving-decisions.md#the-message) about the case, with `judging` added. Its `event` is `waiting` while new files are not judged yet. `curl http://127.0.0.1:8321/cases` tells whether the tool is at work, and how many cases wait to be judged.

If a person corrected the mask, `http://127.0.0.1:8321/cases/grid3/corrected` gives it as a TIFF file. Otherwise the answer is status 404.

## From Python

This needs nothing but Python 3.

```python send.py
import json, pathlib, secrets, urllib.error, urllib.request

def send(case, files, address="http://127.0.0.1:8321/cases", password=None):
    """files: {"image": path, "model_1": path, ...}. Leave out the image to add masks to a case you sent before."""
    mark = secrets.token_hex(16)
    body = f'--{mark}\r\nContent-Disposition: form-data; name="case"\r\n\r\n{case}\r\n'.encode()
    for name, path in files.items():
        body += f'--{mark}\r\nContent-Disposition: form-data; name="{name}"; filename="file.tif"\r\n\r\n'.encode()
        body += pathlib.Path(path).read_bytes() + b"\r\n"
    body += f"--{mark}--\r\n".encode()
    headers = {"Content-Type": f"multipart/form-data; boundary={mark}"}
    if password:
        headers["Authorization"] = f"Bearer {password}"
    try:
        with urllib.request.urlopen(urllib.request.Request(address, body, headers), timeout=120) as answer:
            return json.load(answer)
    except urllib.error.HTTPError as e:
        raise RuntimeError(json.load(e)["error"])

if __name__ == "__main__":
    print(send("grid4", {"image": "my-images/images/img_0084.tif",
                         "model_1": "my-images/masks/model_1/img_0084.tif",
                         "model_2": "my-images/masks/model_2/img_0084.tif"}))
```

```sh
uv run send.py
```

## When something is wrong

You get an error status and one sentence. Nothing is saved then.

```json error
{"error": "There is no mask. Send each mask in a field with the name of its model, for example model_1."}
```

| Status | Means |
|---|---|
| 202 | Saved. The case will be judged |
| 400 | Something in the upload is wrong. Correct it before you send again |
| 401 | The password is missing or wrong |
| 403 | The call came from a web page, or used another name for this computer than `127.0.0.1` or `localhost` |
| 404 | The address is wrong, there is no such case, or the tool was not started with `serve` |
| 411 | The upload does not say how long it is (`Content-Length`) |
| 413 | More than 1 GB. Save the files in the folder instead |
| 500 | The tool could not save it, for example as the disk is full. Send it again later |

- **No answer at all?** Send the same case again. The same files twice change nothing, and give no second message.
- **A damaged TIFF** is taken, and then goes to a person with the reason.
- **Names** have at most 100 characters and cannot hold `/ \ : * ? " < > |`. They also cannot start or end with a dot or a space, or end in `.tif`.

## Files in a folder instead

Good for big volumes, and for software that can only save files. Save them in `cases/images` and `cases/masks/<model>`, as in [Your folder](your-folder.md). The tool looks every two seconds and waits until the files of a case have stopped changing. If masks are missing, or still the ones of the image before, it waits half a minute for them. Save a new image before its masks, or the new masks are judged with the old image. A web call is safer, as it brings the whole case at once. If you do not need the page or the web call, `maskcheck run cases --object lamella --watch` is enough.

## From another computer

The address above only works on the computer that runs the tool. For others, open a second address with `--listen`, and choose a password. Stop the tool first (Ctrl-C), then:

```sh
MASKCHECK_PASSWORD="a long password" maskcheck serve cases --object lamella --port 8321 --listen 0.0.0.0:8400
```

On Windows:

```powershell
$env:MASKCHECK_PASSWORD = "a long password"
maskcheck serve cases --object lamella --port 8321 --listen 0.0.0.0:8400
```

On the other computer, use the name of the first one in place of `lab-computer`:

```sh
curl http://lab-computer:8400/cases \
  -H "Authorization: Bearer a long password" \
  -F case=grid5 \
  -F image=@my-images/images/img_0159.tif \
  -F model_1=@my-images/masks/model_1/img_0159.tif
```

- This second address takes cases and tells what holds for one. The inbox stays on the first computer.
- **The connection is not encrypted,** so the password and the images can be read on the way. Put your own HTTPS server in front of it.
- A web page cannot send cases from a browser. Programs can.
