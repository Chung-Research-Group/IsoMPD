"""Survey of the SI parts: structure, long paragraphs, long sentences, style flags, references to the main text."""
import re, glob, os, collections
P = "/home/claude/x/v14/c/si/parts/"
def clean(s):
    out, i = [], 0
    while True:                                           # author notes out
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        i = k
    s = "".join(out)
    for name in ("figure", "table", "longtable", "tabular"): s = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (name, name), "\n\n", s, flags=re.S)
    s = re.sub(r"\\begin\{(equation|align|verbatim|lstlisting)\*?\}.*?\\end\{\1\*?\}", " [eq] ", s, flags=re.S)
    return s
tot = collections.Counter()
for f in sorted(glob.glob(P + "s*.tex")):
    raw = open(f).read(); s = clean(raw); paras = [" ".join(b.split()) for b in re.split(r"\n\s*\n", s) if b.strip()]
    text = [p for p in paras if not re.match(r"\\(section|subsection|subsubsection|label|clearpage|newpage|title|maketitle|author|affil|date|begin|end|renewcommand|setcounter|tableofcontents)", p) or len(p.split()) > 25]
    w = [len(p.split()) for p in text]; sec = re.findall(r"\\section\{([^}]*)\}", raw); sub = len(re.findall(r"\\subsection\{", raw))
    longp = [x for x in w if x > 300]; sent = [x for p in text for x in re.split(r"(?<=[.])\s+(?=[A-Z$\\\[])", p)]; longs = [x for x in sent if len(x.split()) > 50]
    flags = {"should": len(re.findall(r"\bshould\b", s)), "about N": len(re.findall(r"\babout \\?V?\{?\d", s)), "em dash": s.count("---") + s.count("—"), "numeral start": sum(1 for x in sent if re.match(r"\d|\\V\{", x)), "lattice": s.count("lattice form"), "notes": raw.count(r"\fillin[")}
    tot.update({"words": sum(w), "paras": len(text), "long paras": len(longp), "long sents": len(longs)})
    print(f"{os.path.basename(f)} | {sec[0][:48] if sec else '-':48s} | subsec {sub:2d} | paras {len(text):3d} | words {sum(w):5d} | >300w {len(longp)} {longp} | sent>50w {len(longs)} | " + ", ".join(f"{k} {v}" for k, v in flags.items() if v))
print(dict(tot))
main_refs = collections.Counter(m for f in glob.glob(P + "s*.tex") for m in re.findall(r"((?:Figure|Table|Section|eq|eqs)~?[\w.\\{}~]{0,12}\s*(?:[a-d])?\s*of the main text)", open(f).read())); print("references to the main text:", dict(main_refs))
