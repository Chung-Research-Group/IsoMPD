import re, glob, os, sys
P = "/home/claude/x/v14/c/si/parts/"
def clean(s):
    out, i = [], 0
    while True:
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        i = k
    s = "".join(out)
    for name in ("figure", "table", "longtable"): s = re.sub(r"\\begin\{%s\*?\}.*?\\end\{%s\*?\}" % (name, name), "\n\n[FLOAT]\n\n", s, flags=re.S)
    s = re.sub(r"\\begin\{(equation|align|verbatim)\*?\}.*?\\end\{\1\*?\}", " [eq] ", s, flags=re.S)
    s = re.sub(r"\\cite\{[^}]*\}", "", s); s = re.sub(r"\\ce\{([^}]*)\}", r"\1", s); s = re.sub(r"\\(ref|label)\{[^}]*\}", "#", s); s = re.sub(r"\\V\{[^}]*\}", "N", s); return s.replace("~", " ").replace(r"\%", "%")
n = 0; files = sys.argv[1:] or sorted(os.path.basename(f) for f in glob.glob(P + "s*.tex"))
for f in files:
    s = clean(open(P + f).read()); fl = 0
    for block in re.split(r"\n\s*\n", s):
        b = " ".join(block.split())
        if not b or b.startswith("%"): continue
        if b == "[FLOAT]": fl += 1; continue
        m = re.match(r"\\(section|subsection|subsubsection|paragraph)\*?\{((?:[^{}]|\{[^}]*\})*)\}\s*#?\s*(.*)", b)
        if m:
            print(("\n## " if m.group(1) == "section" else "# ") + f"[{f}] " + m.group(2)); b = m.group(3)
            if not b: continue
        if re.match(r"\\(clearpage|newpage|title|maketitle|author|affil|date|begin|end|renewcommand|setcounter|tableofcontents)", b): continue
        n += 1; sent = re.split(r"(?<=[.])\s+(?=[A-Z$\\\[])", b); w = lambda x, k: " ".join(x.split()[:k]) + (" …" if len(x.split()) > k else "")
        print(f"P{n} ({len(b.split())}w{', after %d floats' % fl if fl else ''}): {w(sent[0], 24)}"); fl = 0
