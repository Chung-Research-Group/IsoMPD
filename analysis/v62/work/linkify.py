"""Make the references to figures and tables blue, in main.tex and in si.tex (changes the file in place; a second run changes nothing).
Same document:   "Figure~\\ref{fig:x}a"   -> \\floatref{Figure~}{fig:x}{a}    blue; word, number, and panel letter form one link to the item
Other document:  "Figure~\\SIref{fig:x}"  -> \\xfloatref{Figure~}{fig:x}{}    blue, no link (main text -> SI; in the SI: \\Mref -> main text)
In the combined PDF (compiled with \\def\\combinedbuild{1}), the references to the other document carry the address xref:<label>,
which merge_combined.py turns into links inside the one file. usage: linkify.py file.tex"""
import re, sys
p = sys.argv[1]; s = open(p).read(); is_main = "\\newcommand{\\SIref}[1]{" in s or "\\DeclareRobustCommand{\\SIref}" in s
MAC = ("\\definecolor{floatlink}{RGB}{0,0,255}\n"
       "\\DeclareRobustCommand{\\floatref}[3]{\\hyperref[#2]{\\textcolor{floatlink}{#1\\ref*{#2}#3}}}   % blue link to a figure or table: word, number, panel letter\n"
       "\\newif\\ifcombinedpdf \\ifdefined\\combinedbuild \\combinedpdftrue \\fi   % combined PDF of the main text and the SI\n"
       "\\DeclareRobustCommand{\\xref}[1]{\\ifcombinedpdf\\href{xref:#1}{\\xnum{#1}}\\else\\xnum{#1}\\fi}   % number of an item of the other document\n"
       "\\DeclareRobustCommand{\\xfloatref}[3]{\\ifcombinedpdf\\href{xref:#2}{\\textcolor{floatlink}{#1\\xnum{#2}#3}}\\else\\textcolor{floatlink}{#1\\xnum{#2}#3}\\fi}   % figure or table of the other document, blue\n")
if is_main: MAC += "\\DeclareRobustCommand{\\SIref}[1]{\\xref{#1}}\n"
else: MAC += ("\\makeatletter\\newcommand{\\xnum}[1]{\\@ifundefined{mainref@#1}{\\textbf{??}}{\\csname mainref@#1\\endcsname}}\\makeatother   % numbers of the main text (main_refs.tex is written from main.aux by mk_main_refs.py)\n"
              "\\InputIfFileExists{main_refs.tex}{}{}\n\\DeclareRobustCommand{\\Mref}[1]{\\xref{#1}}\n")
if "\\floatref}[3]" not in s:
    key = "\\usepackage[hidelinks]{hyperref}\n"; assert s.count(key) == 1, "hyperref line not found"; s = s.replace(key, key + MAC)
    if is_main: a = "\\newcommand{\\SIref}[1]{"; assert s.count(a) == 1; s = s.replace(a, "\\newcommand{\\xnum}[1]{")
i = s.index("\\begin{document}"); head, body = s[:i], s[i:]; n = {"same": 0, "other": 0}
SUF = r"([a-h](?:--[a-h])?(?![A-Za-z]))?"
def same(m): n["same"] += 1; return "\\floatref{%s}{%s}{%s}" % ((m.group(1) + "~") if m.group(1) else "", m.group(2), m.group(3) or "")
def other(m): n["other"] += 1; return "\\xfloatref{%s}{%s}{%s}" % ((m.group(1) + "~") if m.group(1) else "", m.group(2), m.group(3) or "")
body = re.sub(r"(?:(Figures?|Tables?)~)?\\ref\{((?:fig|tab):[^}]+)\}" + SUF, same, body)
body = re.sub(r"(?:(Figures?|Tables?)~)?\\(?:SIref|Mref)\{((?:fig|tab):[^}]+)\}" + SUF, other, body)
open(p, "w").write(head + body)
left = len(re.findall(r"\\(?:ref|SIref|Mref)\{(?:fig|tab):", body)); print(f"{p.split('/')[-1]}: linked {n['same']} references to figures and tables of this document; colored {n['other']} of the other document; left: {left}")
