"""Version 48, Results (first file): cross-validation as the accuracy of record, test set with the training set without related structures, new numbers."""
p = "/home/claude/x/v48/tex/b2_results_a.tex"; s = open(p).read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)
# example MOF of Figure 1c
rep(r"for a test MOF whose RMSRE for \ce{CO2} (7.0\%; Langmuir model, 21.4\%) is close to the median of the test set. The reference $\ln K$ starts at the Widom value, follows the Langmuir line up to a fractional loading of approximately 0.15, and then falls below it, by a factor of 2.3 in $K$ at $x = 0.5$ and of 8.2 at $x = 0.8$.",
    r"for a test MOF whose RMSRE for \ce{CO2} (7.8\%; Langmuir model, 17.6\%) is close to the median of the test set. The reference $\ln K$ starts at the Widom value, stays within 20\% of the Langmuir line up to a fractional loading of 0.4, and then falls below it, by a factor of 1.6 in $K$ at $x = 0.5$ and of 9.0 at $x = 0.8$.")
rep(r"The direction of the deviation is typical, and its size is above the median: for 71\% to 74\% of the test MOFs,", r"The deviation is typical in direction and in size: for 71\% to 74\% of the test MOFs,")
# accuracy: cross-validation first, then the test set
a0 = s.index("For the 201 test MOFs, the $K(x)$ model gives median RMSREs of 6.7\\%"); a1 = s.index("The errors have a tail.")
new = (r"In the cross-validation over the clusters, each of the 2,064 structures is predicted by models that were not trained on its cluster. The $K(x)$ model gives median RMSREs of 7.9\% for \ce{CO2} (95\% CI, 7.6 to 8.3), 5.5\% for \ce{CH4} (5.3 to 6.0), and 2.5\% for \ce{N2} (2.4 to 2.7). "
       r"The Langmuir model with the same Henry coefficient and saturation loading, which has no fitted parameter, gives 20.1\%, 12.0\%, and 6.5\% for the same structures. The $K(x)$ model is the more accurate of the two for 84\% to 88\% of the 1,315 clusters, "
       r"with median paired differences of $-12.0$ percentage points for \ce{CO2} (95\% CI, $-12.9$ to $-11.0$), $-6.8$ for \ce{CH4} ($-7.4$ to $-6.2$), and $-4.0$ for \ce{N2} ($-4.3$ to $-3.7$). These values are the accuracies of record." "\n\n"
       r"The other analyses use the test set, for which the models were trained on the 1,470 training MOFs. For the 201 test MOFs, the $K(x)$ model gives 7.4\% for \ce{CO2}, 5.5\% for \ce{CH4}, and 2.5\% for \ce{N2} (Figure~\ref{fig:accuracy}), with mean absolute errors of 0.22, 0.12, and 0.04~mol/kg. "
       r"The Langmuir model gives 17.5\%, 12.5\%, and 6.4\% and overestimates the uptake by a median of 14\%, 9\%, and 4\%. The $K(x)$ model is the more accurate of the two for 87\% to 88\% of the 165 test clusters, with median paired differences of $-11.2$ percentage points for \ce{CO2} (95\% CI, $-13.4$ to $-8.8$), $-6.7$ for \ce{CH4} ($-8.2$ to $-5.7$), and $-4.1$ for \ce{N2} ($-5.1$ to $-2.9$). "
       r"Part of this gain needs no property of the MOF beyond the two limits. A Langmuir model whose capacity is scaled by one constant per gas, fitted on the training set, gives 12.8\%, 8.3\%, and 5.0\%, and the mean curve of $\ln K(x) - \ln K(0)$ over the training MOFs of each gas, applied to every test MOF, gives 13.2\%, 7.3\%, and 5.4\% (Section~\SIref{sec:models})." "\n\n"
       r"The test set is one draw of 165 clusters. Random sets of clusters of this size, drawn from the cross-validation, give medians of 7.0\% to 9.1\% for \ce{CO2}, 4.7\% to 6.6\% for \ce{CH4}, and 2.1\% to 3.1\% for \ce{N2} for the $K(x)$ model (central 95\%), and the medians of the test set lie within these ranges (Section~\SIref{sec:twins}). "
       r"Differences of a few tenths of a percentage point between the test set and the cross-validation are therefore within the variation between draws. Related structures in the training set lower the errors: with the 183 structures that share a cluster with a test MOF added to the training set, the $K(x)$ model gives 7.0\%, 4.9\%, and 2.3\% for the test MOFs. "
       r"For the 53 test MOFs that have such a structure, the errors fall from 8.5\%, 5.0\%, and 2.5\% to 5.3\%, 3.5\%, and 1.2\%, and for the other 148 they do not change by more than 0.4 percentage points." "\n\n")
s = s[:a0] + new + s[a1:]
# tail and MPD errors
rep(r"For one test group in ten, the RMSRE exceeds 16.5\% (\ce{CO2}), 12.7\% (\ce{CH4}), and 7.2\% (\ce{N2}), and two of the 201 predicted MPDs for \ce{CO2} and one for \ce{N2} give an isotherm with a spurious step.",
    r"For one test cluster in ten, the RMSRE exceeds 17.4\% (\ce{CO2}), 14.1\% (\ce{CH4}), and 7.4\% (\ce{N2}), and two of the 201 predicted MPDs for \ce{CO2}, one for \ce{CH4}, and one for \ce{N2} give an isotherm with a spurious step.")
rep(r"is 0.50, 0.39, and 0.08, against 1.30, 0.80, and 0.46 for the Langmuir model, and $P^{\ast}_N$ of eq~\ref{eq:pn} does not increase over the whole range for 10, 17, and 6 of the 201 predicted MPDs.",
    r"is 0.60, 0.43, and 0.10, against 1.30, 0.81, and 0.46 for the Langmuir model, and $P^{\ast}_N$ of eq~\ref{eq:pn} does not increase over the whole range for 11, 21, and 5 of the 201 predicted MPDs.")
# temperature range
rep(r"Between 250 and 350~K they are 5.9\% to 6.7\% for \ce{CO2}, 4.3\% to 4.8\% for \ce{CH4}, and 2.1\% to 2.5\% for \ce{N2}, against 14.3\% to 20.2\%, 12.1\% to 12.9\%, and 6.3\% to 6.9\% for the Langmuir model with a constant energy $\UW$ per molecule.",
    r"Between 250 and 350~K they are 6.2\% to 7.4\% for \ce{CO2}, 5.3\% to 5.9\% for \ce{CH4}, and 2.2\% to 2.9\% for \ce{N2}, against 14.7\% to 20.0\%, 12.4\% to 13.1\%, and 6.3\% to 7.0\% for the Langmuir model with a constant energy $\UW$ per molecule. In the cross-validation, the $K(x)$ model gives 6.4\%, 5.8\%, and 2.9\% at 250~K and 7.7\%, 5.1\%, and 2.2\% at 350~K.")
rep(r"Without these pressures, the errors of the $K(x)$ model at 250~K are 5.7\%, 4.8\%, and 2.6\%, against 5.9\%, 4.8\%, and 2.5\% with them, and at the other temperatures the two values differ by less than 0.1 percentage points",
    r"Without these pressures, the errors of the $K(x)$ model at 250~K are 6.0\%, 5.8\%, and 2.9\%, against 6.2\%, 5.9\%, and 2.9\% with them, and at the other temperatures the two values differ by at most 0.2 percentage points")
rep(r"to a median of 2.3\% to 5.7\% at 400~K. With energy variances predicted by the same regression, the second-order form gives 5.8\%, 4.2\%, and 1.9\% at 400~K, against 8.6\%, 5.2\%, and 3.8\% with the first-order form",
    r"to a median of 2.3\% to 5.6\% at 400~K. With energy variances predicted by the same regression, the second-order form gives 6.8\%, 4.6\%, and 2.2\% at 400~K, against 9.6\%, 5.5\%, and 4.1\% with the first-order form")
open(p, "w").write(s); print("b2_results_a edited")
