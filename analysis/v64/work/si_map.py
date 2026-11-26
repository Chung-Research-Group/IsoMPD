"""Outline of the SI: sections, their words, floats, and which of their labels the main text cites."""
import re, sys, glob
P = "/home/claude/x/v14/c/si/parts/"; files = ["s00.tex", "s01.tex", "s02.tex", "s03.tex", "s04.tex", "s05.tex", "s06.tex", "s08.tex", "s09.tex", "s10.tex"]
main = "".join(open(f).read() for f in glob.glob("/home/claude/x/v63/tex/b*.tex")); cited = set(re.findall(r"\\SIref\{([^}]+)\}", main))
si = "".join(open(P + f).read() for f in files); sicite = re.findall(r"\\ref\{([^}]+)\}", si)
for f in files:
    s = open(P + f).read(); parts = re.split(r"(?=\\(?:sub)?section\{)", s)
    for p in parts:
        m = re.match(r"\\(sub)?section\{((?:[^{}]|\{[^{}]*\})*)\}", p)
        if not m: continue
        labs = re.findall(r"\\label\{([^}]+)\}", p); fl = [l for l in labs if l.startswith(("fig:", "tab:"))]; sec = [l for l in labs if l.startswith("sec:")]
        words = len(re.sub(r"\\begin\{(table|figure)\}.*?\\end\{\1\}", "", p, flags=re.S).split())
        c_main = [l for l in labs if l in cited]; inside = set(labs); c_si = sorted({l for l in labs if sicite.count(l) > p.count("\\ref{%s}" % l)})
        print(f"{f[:3]} {'   ' if m.group(1) else ''}{m.group(2)[:52]:55s} words {words:4d} | floats {','.join(x.split(':')[1] for x in fl) or '-':40s} | cited in main: {','.join(c_main) or '-'} | cited from other SI sections: {','.join(c_si) or '-'}")
