import re
def norm(x):
    x = re.sub(r"/(private|Users|nothing)[^ ,]*", "PATH", x); x = re.sub(r"\b(img_\d+|[anv][012]|broken)\b(?!\.)", "IMAGE", x); x = re.sub(r"\bmk_\w+", "KEY", x)
    x = re.sub(r"\b\d\d:\d\d\b", "TIME", x); return re.sub(r"\d+(\.\d+)?", "N", x)
words = lambda x: sum(1 for w in x.split() if re.search("[A-Za-z]", w))
