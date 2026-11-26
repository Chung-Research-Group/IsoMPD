"""Version 94, step 2: "computational cost" in the Supporting Information, in two figure scripts, and in the cover letter.
Noun "cost" -> "computational cost" (or "that of ..."); verb "cost" -> "need" with core-hours. No number is changed."""
import pathlib
P = pathlib.Path("/home/claude/x/v14/c/si/parts")
F = pathlib.Path("/home/claude/x/v14/c/figs")
E = {
P / "s10.tex": [
 ("All costs are central processing unit (CPU) times", "All computational costs are central processing unit (CPU) times"),
 ("gives the cost of each kind of simulation for the \\V{w.n} structures, and Table~\\ref{tab:costbench} gives the costs for the benchmark structures.",
  "gives the computational cost of each kind of simulation for the \\V{w.n} structures, and Table~\\ref{tab:costbench} gives that for the benchmark structures."),
 ("The cost of the inputs in this section and in the main text is that of", "The computational cost of the inputs in this section and in the main text is that of"),
 ("inputs with these insertions would cost \\V{c.ws100} core-hours.", "inputs with these insertions would need \\V{c.ws100} core-hours."),
 ("\\caption{Cost of the Simulations for the \\V{w.n} Structures", "\\caption{Computational Cost of the Simulations for the \\V{w.n} Structures"),
 ("\\caption{Cost of the Simulations for the Benchmark Structures", "\\caption{Computational Cost of the Simulations for the Benchmark Structures"),
 ("share one simulation; its cost is given in both rows.}", "share one simulation; its computational cost is given in both rows.}"),
 ("Their cost for the data set was estimated per gas as the mean cost of the saturation GCMC simulation multiplied by the ratio of the cost of the isotherm at 22 pressures and 298~K to the cost of the saturation GCMC simulation.",
  "Their computational cost for the data set was estimated per gas as the mean computational cost of the saturation GCMC simulation multiplied by the ratio of the computational cost of the isotherm at 22 pressures and 298~K to that of the saturation GCMC simulation."),
 ("The cost for $k$ pressures is $k/22$ of this estimate.", "The computational cost for $k$ pressures is $k/22$ of this estimate."),
 ("The cost of TMMC and its ratio to the other costs therefore belong to this protocol.", "The computational cost of TMMC and its ratio to the other computational costs therefore belong to this protocol."),
 ("the TMMC simulations would cost approximately \\V{c.tmmc30} core-hours per MOF.", "the TMMC simulations would need approximately \\V{c.tmmc30} core-hours per MOF."),
 ("The cost of GCMC at three temperatures is taken as three times the estimate for 298~K; for the benchmark structures, the isotherms at 278, 298, and 318~K together cost 3.0 to 4.8 times the isotherm at 298~K",
  "The computational cost of GCMC at three temperatures is taken as three times the estimate for 298~K; for the benchmark structures, the isotherms at 278, 298, and 318~K together need 3.0 to 4.8 times the CPU time of the isotherm at 298~K"),
 ("The costs are measured CPU times and were not normalized.", "The computational costs are measured CPU times and were not normalized."),
 ("With a factor of 1.2 to 1.3, the costs on the scale", "With a factor of 1.2 to 1.3, the computational costs on the scale"),
 ("which is 1.5\\% to 1.6\\% of the cost of TMMC (1.45\\% as measured).", "which is 1.5\\% to 1.6\\% of the computational cost of TMMC (1.45\\% as measured)."),
 ("the inputs cost 8.9 to 9.1 core-hours on this scale", "the inputs need 8.9 to 9.1 core-hours on this scale"),
 ("\\subsection{Cost of the Training Set and Number of Training MOFs}", "\\subsection{Computational Cost of the Training Set and Number of Training MOFs}"),
 ("The costs per MOF given above do not include the TMMC simulations of the training MOFs, which cost \\V{lc.full} core-hours",
  "The computational costs per MOF given above do not include the TMMC simulations of the training MOFs, which needed \\V{lc.full} core-hours"),
 ("which cost \\V{c.wlong.train} core-hours (\\V{c.wlong.pct}\\% of the cost of the TMMC simulations) and are not included in this cost.",
  "which needed \\V{c.wlong.train} core-hours (\\V{c.wlong.pct}\\% of the computational cost of the TMMC simulations) and are not included in this computational cost."),
 ("Up to 800 training MOFs, the selected MOFs cost less TMMC than a random subset of the same size.",
  "Up to 800 training MOFs, the TMMC simulations of the selected MOFs need fewer core-hours than those of a random subset of the same size."),
 ("and Cost of the MPDs of $n$ MOFs with TMMC for the Training MOFs Only\\tn{a}}", "and Computational Cost of the MPDs of $n$ MOFs with TMMC for the Training MOFs Only\\tn{a}}"),
 ("\\multicolumn{3}{c}{Cost ratio for $n$ MOFs\\tn{c}}", "\\multicolumn{3}{c}{Ratio for $n$ MOFs\\tn{c}}"),
 ("\\tn{b}Measured cost of the TMMC simulations", "\\tn{b}Measured computational cost of the TMMC simulations"),
 ("\\tn{c}Cost with TMMC for all $n$ MOFs divided by the cost with TMMC for the training MOFs only.",
  "\\tn{c}Computational cost with TMMC for all $n$ MOFs divided by that with TMMC for the training MOFs only."),
 ("The total cost refers to a set of $n$ MOFs", "The total computational cost refers to a set of $n$ MOFs"),
 ("Both costs are means over the \\V{w.n} MOFs. The cost of a structure varies widely:", "Both computational costs are means over the \\V{w.n} MOFs. The computational cost of a structure varies widely:"),
 ("is the measured cost of the TMMC simulations of the training MOFs.", "is the measured computational cost of the TMMC simulations of the training MOFs."),
 ("The ratio of the two costs approaches", "The ratio of the two computational costs approaches"),
 ("assume MOFs of the kind and cost of this data set.", "assume MOFs of the kind and computational cost of this data set."),
 ("The cost per MOF depends on the saturation loading.", "The computational cost per MOF depends on the saturation loading."),
 ("the mean cost of TMMC is \\V{cn.tm1}", "the mean computational cost of TMMC is \\V{cn.tm1}"),
 ("would cost more per MOF, and its TMMC simulations more in proportion.", "would need more core-hours per MOF, and its TMMC simulations more in proportion."),
 ("Figure~\\ref{fig:scaling} shows the total costs.", "Figure~\\ref{fig:scaling} shows the total computational costs."),
 ("would have cost 404,000 instead of 549,000 core-hours", "would have needed 404,000 instead of 549,000 core-hours"),
 ("so that the training cost is recovered after approximately 14,000 MOFs", "so that the computational cost of the training set is recovered after approximately 14,000 MOFs"),
 ("and the training cost is recovered after approximately 58,000 MOFs", "and the computational cost of the training set is recovered after approximately 58,000 MOFs"),
 ("TMMC would cost 3.6 million core-hours", "TMMC would need 3.6 million core-hours"),
 ("GCMC at eight pressures and three temperatures would cost 0.43 million core-hours", "GCMC at eight pressures and three temperatures would need 0.43 million core-hours"),
 ("TMMC would cost 37 million core-hours", "TMMC would need 37 million core-hours"),
 ("GCMC at one temperature would cost 1.5 million core-hours", "GCMC at one temperature would need 1.5 million core-hours"),
 ("for the mean costs per MOF of this data set and the three gases. (a) Total cost against the number of MOFs. (b) Cost of TMMC for all MOFs divided by the cost of the $K(x)$ route,",
  "for the mean computational costs per MOF of this data set and the three gases. (a) Total computational cost against the number of MOFs. (b) Computational cost of TMMC for all MOFs divided by that of the $K(x)$ route,"),
 ("The horizontal line marks equal cost, and the dotted line the limit of the ratio. (c, d) Costs for the sizes of the two databases. For the $K(x)$ route, the cost of TMMC for the training MOFs is added to the cost of the inputs of all MOFs;",
  "The horizontal line marks equal computational cost, and the dotted line the limit of the ratio. (c, d) Computational costs for the sizes of the two databases. For the $K(x)$ route, the computational cost of TMMC for the training MOFs is added to that of the inputs of all MOFs;"),
 ("The costs of GCMC are estimates.}", "The computational costs of GCMC are estimates.}"),
],
P / "s01.tex": [
 ("{Mean cost (core-h)\\tn{a}}", "{Mean computational cost (core-h)\\tn{a}}"),
 ("whose cost is given in the three rows", "whose computational cost is given in the three rows"),
 ("its cost is given in both rows and counts once per structure. The mean cost for the three gases is",
  "its computational cost is given in both rows and counts once per structure. The mean computational cost for the three gases is"),
],
P / "s02.tex": [
 ("One simulation per macrostate is expensive, so that only every fourth macrostate was simulated.",
  "One simulation per macrostate has a high computational cost, so that only every fourth macrostate was simulated."),
],
P / "s05.tex": [
 ("simulations with 10,000 cycles cost \\V{ws.cpu.total} core-hours", "simulations with 10,000 cycles needed \\V{ws.cpu.total} core-hours"),
],
P / "s08.tex": [
 ("so that the variance model costs at most \\V{vm.refvar.cost} percentage points.", "so that the variance model raises the errors by at most \\V{vm.refvar.cost} percentage points."),
],
F / "fig_cost.py": [
 ('bx.text(4.4e4, 1.07, "equal cost", ha="center"', 'bx.text(4.4e4, 1.07, "equal computational cost", ha="center"'),
 ('bx.set_ylabel("Computational cost of TMMC /\\ncost of $K(x)$ route")', 'bx.set_ylabel("Computational cost of TMMC /\\nthat of the $K(x)$ route")'),
],
F / "fig_scaling_si.py": [
 ('bx.text(8.6e5, 1.07, "equal cost", ha="right"', 'bx.text(8.6e5, 1.07, "equal computational cost", ha="right"'),
 ('bx.set_ylabel("Computational cost of TMMC /\\ncost of $K(x)$ route")', 'bx.set_ylabel("Computational cost of TMMC /\\nthat of the $K(x)$ route")'),
],
pathlib.Path("/home/claude/paper/cover_letter_jctc/Chung_JCTC_cover_letter.tex"): [
 ("but it cost on average 262 core-hours", "but it needed on average 262 core-hours"),
 ("\\textbf{The input simulations cost 3.8 core-hours per MOF, which is 1.5\\% of the cost of the reference simulations.}",
  "\\textbf{The computational cost of the input simulations is 3.8 core-hours per MOF, which is 1.5\\% of that of the reference simulations.}"),
],
}
n = 0
for f, pairs in E.items():
    s = f.read_text()
    for a, b in pairs:
        assert s.count(a) == 1, (f.name, s.count(a), a[:80])
        s = s.replace(a, b); n += 1
    f.write_text(s)
print("replacements:", n)
