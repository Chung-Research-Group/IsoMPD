"""Quick start: the MPD and the isotherms of CO2 in one MOF from four numbers.

The MOF is a test structure of the article (CoRE MOF 2024 identifier 2019[La][nan]3[ASR]4). The script uses
the default models (model set "full"). These models were trained on all 2,064 MOFs, this MOF included.

usage: python examples/quickstart/quickstart.py
"""
import numpy as np

import isompd

# Inputs of CO2, from two short simulations in the rigid framework:
#   Widom insertion at 298 K            -> Henry coefficient and adsorption energy at infinite dilution
#   GCMC at 273 K and 100 bar           -> saturation loading and energy per molecule at saturation
mpd = isompd.predict(
    "CO2",
    henry=1.07089e-3,      # mol/(kg Pa)
    u_widom=-4781.5,       # K
    n_sat=107.88,          # molecules per simulation cell
    u_sat=-4232.8,         # K per molecule
    cell_mass=16.89791,    # kg per mole of simulation cells
)

print(f"maximum macrostate N_max = {mpd.n_max}")
print(f"distance to the training data = {mpd.info['distance']:.2f} "
      f"(99% of the training MOFs lie within {mpd.info['distance_reference']['train_p99']:.2f})\n")

# One MPD gives the isotherm at any pressure and, with the predicted macrostate energies, at other temperatures.
P = np.array([0.1, 0.5, 1.0, 5.0, 10.0, 50.0])                 # bar
print("uptake (mol/kg)   " + "".join(f"{p:>8g} bar" for p in P))
for T in (278.0, 298.0, 318.0):
    print(f"  {T:.0f} K           " + "".join(f"{q:12.3f}" for q in mpd.uptake(T, P)))

# Working capacity of a vacuum swing between 1 and 0.1 bar at 298 K
wc = mpd.uptake(298.0, 1.0) - mpd.uptake(298.0, 0.1)
print(f"\nCO2 working capacity, 1 to 0.1 bar at 298 K: {wc:.2f} mol/kg")

# The Langmuir model with the same Henry coefficient and saturation loading, for comparison
lang = isompd.langmuir_mpd("CO2", mpd.info["lnk0"], mpd.n_max, mpd.info["u_widom"], mpd.cell_mass)
print("Langmuir model, 298 K:" + "".join(f"{q:12.3f}" for q in lang.uptake(298.0, P)))

# Validity of the isotherm at high pressure: probability of the maximum macrostate
print(f"\nprobability of the maximum macrostate at 298 K and 100 bar: {mpd.edge_probability(298.0, 100.0):.1e}")
