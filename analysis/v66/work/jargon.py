"""List sentences of the article that contain file names, code identifiers, commit numbers, compiler and node names, or other wording of the working files (author notes excluded)."""
import re, sys
PAT = r"\\texttt|\\verb|\.def\b|\.py\b|\.csv|\.json|\.pkl|\.cif\b|\.c\}|commit|\bline \d|\bseed\b|\bgcc\b|[Cc]ompiler|\bSG\d|\bnodes? SG|\bscript|function declaration|\binstallation|\bbuild\b|\bdirector|\bfolder|\bfiles?\b|\bflag\b|\bkeyword|lsqnonlin|MATLAB|HistGradient|scikit|NumPy|\bbug\b|\bpatch|\bcode\b|RASPA2\\_|hostname|\bcluster with nodes|out-of-fold|\brecords?\b|\bdraft\b|\bversion\b"
for f in sys.argv[1:]:
    s = open(f).read(); out, i = [], 0
    while True:
        j = s.find(r"\fillin[", i)
        if j < 0: out.append(s[i:]); break
        out.append(s[i:j]); k = s.index("]{", j) + 2; d = 1
        while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
        i = k
    s = "".join(out)
    for ln, line in enumerate(s.split("\n")):
        for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\\$(0-9])", line):
            m = re.findall(PAT, x)
            if m: print(f"[{f.split('/')[-1]}] {sorted(set(m))}: {x[:520]}\n")
