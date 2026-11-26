"""Version 49: one term for the closed form K(N) = K(0)(1 - N/N_s): the Langmuir form (comments 26 to 28 of the student)."""
def edit(path, pairs):
    s = open(path).read()
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:80], s.count(a)); s = s.replace(a, b)
    open(path, "w").write(s)
T = "/home/claude/x/v49/tex/"
edit(T + "b4_methods.tex", [
 (r"$K(N) = K(0)\,(1 - N/N_{\mathrm{s}})$, $\Pi(N)$ is a binomial distribution, and its mean is the Langmuir isotherm.", r"$K(N) = K(0)\,(1 - N/N_{\mathrm{s}})$ (the Langmuir form), $\Pi(N)$ is a binomial distribution, and its mean is the Langmuir isotherm."),
 (r"The Langmuir model is the lattice form with $N_{\mathrm{s}} = \Nmax/1.1$", r"The Langmuir model uses the Langmuir form with $N_{\mathrm{s}} = \Nmax/1.1$")])
edit(T + "b1_intro.tex", [(r"for the lattice (Langmuir) form of $K$", r"for the Langmuir form of $K$")])
print("ok")
