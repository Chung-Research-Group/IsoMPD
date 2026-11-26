"""Version 81: note M4 removed. Reply of the student of 23 Nov 2026 (thread in the group DM): 2,910 entries pass the four checks and have no open metal sites (2,931 after MOFClassifier and the removal of open metal sites; 21 of them fail the four-checker rule, eight of these were among the 2,103);
the source list ASR_data_20250124_internal.csv has 8,856 entries, and CR.json of CoRE-MOF-Tools has one more (2005[Fe][bpq]3[ASR]2)."""
f = "/home/claude/x/v81/tex/b4_methods.tex"; s = open(f).read(); j = s.index(r" \fillin[M4]"); k = s.index("]{", j) + 2; d = 1
while d: d += {"{": 1, "}": -1}.get(s[k], 0); k += 1
assert s[j - 5:j] == "2,910" and s[k] == "."; open(f, "w").write(s[:j] + s[k:])
