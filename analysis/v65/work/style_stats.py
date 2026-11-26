"""Style statistics of the main text against the targets of the calibrated plain style guide (mean sentence length 22 words; 7% of the sentences above 35 words; mean paragraph 112 words)."""
import re, sys
def clean(s):
    out, i = [], 0
    while True:                                   # author notes are not text of the article
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        i = k
    s = "".join(out)
    s = re.sub(r"\\begin\{(figure|table)\}.*?\\end\{\1\}", "", s, flags=re.S); s = re.sub(r"\\begin\{(equation|align)\*?\}.*?\\end\{\1\*?\}", " EQN ", s, flags=re.S)
    s = re.sub(r"\\begin\{abstract\}|\\end\{abstract\}", "\n\n", s); s = re.sub(r"\\(sub)*section\*?\{[^}]*\}|\\paragraph\{[^}]*\}|\\label\{[^}]*\}", "\n\n", s)
    s = re.sub(r"\\cite\{[^}]*\}", "", s); s = re.sub(r"\\(?:SIref|ref|citenum)\{[^}]*\}", "0", s); s = re.sub(r"\$[^$]*\$", "X", s); s = re.sub(r"\\ce\{[^}]*\}", "X", s); s = re.sub(r"\\[a-zA-Z]+\*?", " ", s); s = re.sub(r"[{}~]", " ", s)
    return s
tot = dict(sent=[], para=[])
for f in sys.argv[1:]:
    s = clean(open(f).read()); paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", s) if len(p.split()) > 8]; sents = []
    for p in paras: sents += [x for x in re.split(r"(?<=[.?!])\s+(?=[A-Z0-9(])", p) if len(x.split()) > 2]
    L = [len(x.split()) for x in sents]; PL = [len(p.split()) for p in paras]; t = " ".join(paras); tot["sent"] += L; tot["para"] += PL
    print(f"{f.split('/')[-1]:22s} paragraphs {len(PL):3d} (mean {sum(PL) / len(PL):5.0f}, max {max(PL):4d}, above 180: {sum(x > 180 for x in PL):2d}) | sentences {len(L):3d} (mean {sum(L) / len(L):4.1f}, above 35: {100 * sum(x > 35 for x in L) / len(L):4.1f}%, max {max(L)}) | however {len(re.findall(r'[Hh]owever', t))} whereas {t.count('whereas')} colon {t.count(':')} semicolon {t.count(';')} should {len(re.findall(r'should', t))} we {len(re.findall(r'[Ww]e ', t))} question {t.count('?')}")
L, PL = tot["sent"], tot["para"]; print(f"{'all':22s} paragraphs {len(PL):3d} (mean {sum(PL) / len(PL):5.0f}) | sentences {len(L):3d} (mean {sum(L) / len(L):4.1f}, above 35: {100 * sum(x > 35 for x in L) / len(L):4.1f}%)")
