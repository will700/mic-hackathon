"""Counts the Claude Code tokens one machine spent on this project and turns them into kWh and kg CO2e.

    python3 workspaces/fred/co2/tally_tokens.py            # every Claude Code folder with "mic-hackathon" in its name
    python3 workspaces/fred/co2/tally_tokens.py --match X  # another word in the folder name

It reads the transcripts Claude Code keeps in ~/.claude/projects (one JSON line per reply, each with its token counts),
counts every reply once, and prints the totals. Nothing leaves the machine and no text of any conversation is printed.
Gemini, Antigravity and Codex sessions are not counted: add them by hand in the note.
The method and the sources of the factors: docs/notes/2026-12-17-ai-co2-estimate.md. Standard library only.
"""
import argparse, collections, glob, json, os

# Wh per million tokens. Couch (2026), Claude Opus 4.5, his cautious case with a 100k-token context.
COUCH = {"input": 390, "output": 1950, "cache_write": 490, "cache_read": 39}
# Wh per million tokens of any kind. Hausfather (2026): 170 kWh (70 to 330) for 3.2 billion Claude Code tokens.
HAUSFATHER = {"central": 170e3 / 3200, "low": 70e3 / 3200, "high": 330e3 / 3200}
KG_PER_KWH = {"low": 0.12, "central": 0.35, "high": 0.45}  # data centre electricity; see the note
FIELDS = {"input": "input_tokens", "output": "output_tokens", "cache_write": "cache_creation_input_tokens", "cache_read": "cache_read_input_tokens"}


def tally(root, match):
    seen, per_model, per_day, files = set(), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), 0
    for folder in sorted(glob.glob(os.path.join(root, "*"))):
        if match not in os.path.basename(folder):
            continue
        for path in glob.glob(os.path.join(folder, "**", "*.jsonl"), recursive=True):  # subagents sit in subfolders
            files += 1
            with open(path, encoding="utf-8", errors="replace") as lines:
                for line in lines:
                    if '"usage"' not in line:
                        continue
                    try:
                        record = json.loads(line)
                    except ValueError:
                        continue
                    message = record.get("message")
                    if not isinstance(message, dict) or not message.get("usage"):
                        continue
                    key = (message.get("id"), record.get("requestId"))  # one reply is written once per block of content
                    if key in seen:
                        continue
                    seen.add(key)
                    for bucket in (per_model[message.get("model", "?")], per_day[str(record.get("timestamp", "?"))[:10]]):
                        bucket["requests"] += 1
                        for name, field in FIELDS.items():
                            bucket[name] += message["usage"].get(field) or 0
    return per_model, per_day, files


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", default=os.path.join(os.path.expanduser("~"), ".claude", "projects"))
    parser.add_argument("--match", default="mic-hackathon")
    args = parser.parse_args()
    per_model, per_day, files = tally(args.root, args.match)
    total = collections.Counter()
    for table in (per_model, per_day):
        for name in sorted(table):
            row = table[name]
            if table is per_model:
                total.update(row)
            print(f"{name:<22} requests {row['requests']:>6}  input {row['input']:>9,}  output {row['output']:>10,}  "
                  f"cache write {row['cache_write']:>12,}  cache read {row['cache_read']:>13,}")
        print()
    tokens = sum(total[name] for name in FIELDS)
    couch = sum(total[name] * COUCH[name] for name in FIELDS) / 1e9
    low, mid, high = (tokens * HAUSFATHER[k] / 1e9 for k in ("low", "central", "high"))
    central = (couch + mid) / 2
    print(f"{files} transcripts, {total['requests']:,} requests, {tokens / 1e6:.1f} million tokens")
    print(f"kWh: {couch:.1f} by Couch's factors, {mid:.1f} by Hausfather's rate ({low:.1f} to {high:.1f}); central {central:.1f}")
    print(f"kg CO2e: {central * KG_PER_KWH['central']:.1f} central ({low * KG_PER_KWH['low']:.1f} to {max(high, couch) * KG_PER_KWH['high']:.1f})")
    print(f"For the note: | <name> | {total['requests']:,} | {total['output'] / 1e6:.2f} | {total['cache_write'] / 1e6:.1f} | "
          f"{total['cache_read'] / 1e6:.1f} | {central:.1f} |")


if __name__ == "__main__":
    main()
