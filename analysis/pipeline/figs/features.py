"""Inputs of each predictor (shared by the accuracy figure and the tables), and the order of the predictors.
Columns: K_H, U_W, N_sat and U_sat of the gas; five geometric descriptors, cell mass, energy histograms; N_max, (K_H, U_W) and U_sat of the other two gases.
1 input, 0 not used, 2 predicted from the marked inputs. In the Widom-only model (kn3_geow), N_max and U_sat of the three gases are predicted from the
Widom results of the three gases and the geometric descriptors; kn3_geow8 is the earlier route (N_max of the gas from the geometry, K_H and U_W).
Version 37: K_H and N_sat enter per mass of the simulation cell, and the cell mass is not an input of any model (the column is kept and is zero)."""
FEATS = ("kh", "uw", "nsat", "usat", "geo", "mass", "hist", "nmax_o", "khuw_o", "usat_o")
#                  kh uw ns us ge ma hi no ko uo    regression
INPUTS = {"kn3x":        ((1, 1, 1, 1, 1, 0, 0, 1, 1, 1), "GBT"),
          "kn3x_nousat": ((1, 1, 1, 0, 1, 0, 0, 1, 1, 0), "GBT"),
          "x:kx_cross":  ((1, 1, 1, 1, 0, 0, 0, 1, 1, 1), "GBT"),
          "x:kx_geo":    ((1, 1, 1, 1, 1, 0, 0, 0, 0, 0), "GBT"),
          "all_kh":      ((1, 0, 1, 0, 1, 0, 1, 0, 0, 0), "GBT"),
          "x:kx_xn":     ((1, 1, 1, 1, 0, 0, 0, 1, 0, 0), "GBT"),
          "x:kx_xw":     ((1, 1, 1, 1, 0, 0, 0, 0, 1, 0), "GBT"),
          "x:kx_xu":     ((1, 1, 1, 1, 0, 0, 0, 0, 0, 1), "GBT"),
          "kn3":         ((1, 1, 1, 1, 0, 0, 0, 0, 0, 0), "GBT"),
          "kn3_nousat":  ((1, 1, 1, 0, 0, 0, 0, 0, 0, 0), "GBT"),
          "kn2":         ((1, 0, 1, 0, 0, 0, 0, 0, 0, 0), "GBT"),
          "kn3_geow":    ((1, 1, 2, 2, 1, 0, 0, 2, 1, 2), "GBT"),
          "kn3_geow8":   ((1, 1, 2, 0, 1, 0, 0, 0, 0, 0), "GBT"),
          "langmuir":    ((1, 0, 1, 0, 0, 0, 0, 0, 0, 0), "Langmuir"),
          "all":         ((0, 0, 1, 0, 1, 0, 1, 0, 0, 0), "GBT"),
          "nn_kh":       ((1, 0, 1, 0, 1, 0, 1, 0, 0, 0), "nearest MOF"),
          "nearest":     ((0, 0, 1, 0, 1, 0, 1, 0, 0, 0), "nearest MOF")}
def order(keys, median, gases=("CO2", "CH4", "N2")):
    """Keys from the lowest to the highest error: mean rank of the median RMSRE over the gases, ties by the first gas. median(gas, key) -> float."""
    rank = {k: sum(sorted(keys, key=lambda q: median(g, q)).index(k) for g in gases) / len(gases) for k in keys}
    return sorted(keys, key=lambda k: (rank[k], median(gases[0], k)))

# number of input quantities (geometry: five descriptors; other gases: two values each of N_max and U_sat and four of K_H and U_W; energy histograms: 28 bins for CO2
# and 14 for CH4 and N2, so that the models with all descriptors have 20 to 35 inputs); the predicted N_max is not counted as an input
NFEAT = {"langmuir": (2, "2"), "kn2": (2, "2"), "kn3_nousat": (3, "3"), "kn3": (4, "4"), "x:kx_xn": (6, "6"), "x:kx_xu": (6, "6"), "x:kx_xw": (8, "8"), "kn3_geow8": (7, "7"), "kn3_geow": (11, "11"), "x:kx_geo": (9, "9"),
         "x:kx_cross": (12, "12"), "kn3x_nousat": (14, "14"), "kn3x": (17, "17"), "all": (20, "20 to 34"), "nearest": (20, "20 to 34"), "all_kh": (21, "21 to 35"), "nn_kh": (21, "21 to 35")}
def order_by_inputs(keys, median, gases=("CO2", "CH4", "N2")):
    """Keys from the fewest to the most input quantities; ties from the lowest to the highest error (order())."""
    by_err = order(keys, median, gases); return sorted(keys, key=lambda k: (NFEAT[k][0], by_err.index(k)))

# main text (Figure 2): one row per predictor that the text discusses, in the order of the text; the input matrix has eight columns
# (K_H, U_W, N_sat, U_sat of the gas; geometry; energy histograms; other two gases: K_H and U_W; N_sat and U_sat)
MAIN = ("langmuir", "kn2", "kn3_nousat", "kn3", "kn3x", "kn3_geow", "all", "all_kh")
MAIN_NAME = {"langmuir": "Langmuir model", "kn2": "$K(x)$ without energies", "kn3_nousat": "$K(x)$ without $U_\\mathrm{sat}$", "kn3": "$K(x)$ model", "kn3x": "Extended $K(x)$ model",
             "kn3_geow": "Widom-only model", "all": "Structure descriptors", "all_kh": "Structure descriptors, $K_\\mathrm{H}$"}
def main_inputs(key):
    m = INPUTS[key][0]; assert m[7] == m[9], key  # N_max and U_sat of the other gases are both inputs, both predicted, or both absent
    return (m[0], m[1], m[2], m[3], max(m[4], m[5]), m[6], m[8], m[7])
