"""ZIF-9, CoRE MOF 2024 entry 2015[Co][sod]3[ASR]1: the file in the group's Dropbox (dataset-v9-1/CR/ASR) could not be copied to this
machine. Its P1 atom list consists of blocks of six atoms related by (x,y,z), (y,z,x), (z,x,y) and their inverses. The first atom of
each of the 29 blocks was transcribed from the file; this script regenerates the 174 atoms and writes a P1 CIF (charges omitted)."""
import sys, numpy as np
A = 14.2869; ALPHA = 107.282
U = """Co 0.98761 0.72921 0.25998
H 0.89980 0.49490 0.08950
H 0.79940 0.68000 0.35340
H 0.64860 0.58360 0.37230
H 0.19930 0.75550 0.21250
H 0.82310 0.65580 0.02330
H 0.75170 0.61550 0.83740
H 0.04550 0.67260 0.83450
H 0.86090 0.62620 0.74690
H 0.59210 0.30470 0.13440
H 0.54430 0.40010 0.26320
C 0.85346 0.49581 0.12473
C 0.78297 0.54922 0.23079
C 0.75632 0.60497 0.30951
C 0.66794 0.54702 0.32054
C 0.13881 0.73278 0.14748
C 0.97679 0.68613 0.03704
C 0.86713 0.65960 0.98537
C 0.82680 0.63690 0.87710
C 0.04208 0.68958 0.98189
C 0.00039 0.66792 0.87229
C 0.89150 0.64150 0.82190
C 0.72245 0.43794 0.16658
C 0.63155 0.37981 0.17704
C 0.60708 0.43760 0.25532
N 0.86677 0.58478 0.20251
N 0.04150 0.71408 0.14484
N 0.14755 0.71991 0.05435
N 0.76936 0.40496 0.09892"""
rows = []
for line in U.splitlines():
    s, x, y, z = line.split(); x, y, z = float(x), float(y), float(z)
    for p in ((x, y, z), (y, z, x), (z, x, y)): rows.append((s, *p))
    for p in ((x, y, z), (y, z, x), (z, x, y)): rows.append((s, *[round(1 - v, 5) for v in p]))
out = sys.argv[1]
with open(out, "w") as fh:
    fh.write("# ZIF-9, CoRE MOF 2024 entry 2015[Co][sod]3[ASR]1; regenerated from the 29 symmetry-unique atoms of the database file (see make_zif9_cif.py)\n")
    fh.write("data_ZIF9_CoRE\n_cell_length_a %.4f\n_cell_length_b %.4f\n_cell_length_c %.4f\n_cell_angle_alpha %.3f\n_cell_angle_beta %.3f\n_cell_angle_gamma %.3f\n" % (A, A, A, ALPHA, ALPHA, ALPHA))
    fh.write("_symmetry_space_group_name_H-M 'P 1'\n_symmetry_Int_Tables_number 1\nloop_\n_symmetry_equiv_pos_as_xyz\n'x, y, z'\nloop_\n_atom_site_type_symbol\n_atom_site_label\n_atom_site_fract_x\n_atom_site_fract_y\n_atom_site_fract_z\n")
    cnt = {}
    for s, x, y, z in rows: cnt[s] = cnt.get(s, 0) + 1; fh.write("%-2s %s%d %.5f %.5f %.5f\n" % (s, s, cnt[s], x, y, z))
print("written", out, cnt)
