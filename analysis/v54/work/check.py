"""Compare an old and a new LaTeX text: numbers, citations, references, notes, figures and tables."""
import re, sys, collections
def strip_notes(s):                       # author notes are compared separately
    out, notes, i = [], [], 0
    while True:
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        notes.append(s[j:k]); i = k
    return "".join(out), notes
def env(s, name): return re.findall(r"\\begin\{%s\}.*?\\end\{%s\}" % (name, name), s, flags=re.S)
def body(s):
    for name in ("figure", "table", "equation", "align"): s = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (name, name), " ", s, flags=re.S)
    return s
def nums(s):
    s = re.sub(r"\\(cite|ref|SIref|label|eqref)\{[^}]*\}", " ", s); s = re.sub(r"\\ce\{[^}]*\}", " ", s)
    return collections.Counter(re.findall(r"(?<![A-Za-z_\\{])\d[\d,]*(?:\.\d+)?", s))
def keys(s, cmd): return collections.Counter(k.strip() for m in re.findall(r"\\%s\{([^}]*)\}" % cmd, s) for k in m.split(","))
old, new = open(sys.argv[1]).read(), open(sys.argv[2]).read()
o, on = strip_notes(old); n, nn = strip_notes(new)
print("notes identical:", on == nn, len(on), len(nn))
for name in ("figure", "table", "equation"): print(name, "environments identical:", env(old, name) == env(new, name), len(env(old, name)))
ob, nb = body(o), body(n); a, b = nums(ob), nums(nb)
print("numbers only in the new text:", sorted((b - a).elements()))
d = sorted((a - b).elements()); print("numbers dropped from the text (%d):" % len(d), " ".join(d))
for cmd in ("cite", "ref", "SIref"):
    x, y = keys(ob, cmd), keys(nb, cmd); print(cmd, "| new only:", sorted(set(y) - set(x)), "| dropped:", sorted(set(x) - set(y)))
w = lambda t: len(re.sub(r"\\[a-zA-Z]+|[{}$~]", " ", t).split()); print("words (text without floats and notes): old", w(ob), "new", w(nb))
sent = re.split(r"(?<=[.])\s+(?=[A-Z\\])", re.sub(r"\s+", " ", nb)); long = [x for x in sent if len(x.split()) > 45]; print("sentences:", len(sent), "| longer than 45 words:", len(long))
print("starts with a numeral:", [x[:40] for x in sent if x[:1].isdigit()]); print("em dash:", new.count("—") + new.count("---"), "| 'about N':", len(re.findall(r"\babout \d", nb)), "| should:", len(re.findall(r"\bshould\b", nb)))
