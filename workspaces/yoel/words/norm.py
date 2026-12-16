"""What counts as one text, and as a word. Names of images, folders, models and keys are not our words, and neither are commands to copy."""
import re
def norm(x):
    x = re.sub(r"/(private|Users|nothing)[^ ,]*", "PATH", x); x = re.sub(r"\b(img_\d+|[anv][012]|broken)\b(?!\.)", "IMAGE", x); x = re.sub(r"\bmk_\w+", "KEY", x)
    x = re.sub(r"\b\d\d:\d\d\b", "TIME", x); return re.sub(r"\d+(\.\d+)?", "N", x)
def words(x):
    if re.match(r"(curl|-F|# |tailscale serve|caddy rev|maskcheck serve|https?://\S+$|whsec_)", x): return 0
    return sum(1 for w in x.split() if re.search("[A-Za-z]", w) and not re.match(r"\W*(IMAGE|PATH|KEY|TIME|img_N|img_\d+|model_\w+|N)\W*$", w))
