# Tools

The two scripts in this folder draw the logo and the figures of the README. They write SVG files to `docs/assets/`.

| Script | Output files in `docs/assets/` | Content |
| --- | --- | --- |
| `make_logo.py` | `isompd-logo.svg`, `isompd-logo-dark.svg`, `isompd-icon.svg` | The logo, the logo for a dark background, and the mark alone |
| `make_figures.py` | `workflow.svg`, `speedup.svg` | The inputs and outputs of a prediction, and the computational cost |

Run the scripts from the repository root. After a change, commit the changed files in `docs/assets/` together with the script.

## make_logo.py

The mark shows a macrostate probability distribution as bars over the number of adsorbed molecules N. An orange curve shows the isotherm that follows from it. The three files are:

| File | Content |
| --- | --- |
| `isompd-logo.svg` | The mark and the word "IsoMPD" |
| `isompd-logo-dark.svg` | The same logo, with light text for a dark background |
| `isompd-icon.svg` | The mark alone |

The script needs:

- matplotlib and NumPy. matplotlib gives the outlines of the letters.
- The font Inter Display Bold (SIL Open Font License). The default file is `/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf`.

```sh
python tools/make_logo.py
```

To use a different font file, add `--font-bold`:

```sh
python tools/make_logo.py --font-bold /path/to/InterDisplay-Bold.otf
```

The SVG files hold the letters as outlines. Thus they do not need the font.

## make_figures.py

`workflow.svg` shows what a prediction needs and what it gives, from left to right:

- The inputs for CO2, CH4, and N2: the Widom insertion, the saturation GCMC simulation, and the geometric descriptors (`kx-extended` and `widom-only` only)
- The model
- The predicted MPD at 298 K, reweighted to 0.1, 1, and 10 bar
- The isotherms at 250, 298, and 350 K from the same MPD, with the TMMC isotherms as points

The example is CO2 in the test MOF `2011[V][bpq]3[ASR]1`. The script predicts its MPD with `kx-extended` of the model set `article`, which was trained without this MOF. The TMMC isotherms come from `examples/benchmark/test_set_reference.npz`.

`speedup.svg` shows the computational cost in two panels:

- Panel a gives the core-hours per MOF for the three gases: TMMC, GCMC at eight pressures and three temperatures, and the inputs of IsoMPD.
- Panel b gives the total core-hours for three databases of MOFs (ToBaCCo, hMOF, and ARC-MOF), as in Figure S7 of the article.

The script holds the cost values as constants. It does not read them from a file.

The script needs:

- matplotlib and NumPy
- The package `isompd`. Install it with `python -m pip install -e .` before you run the script.
- `examples/benchmark/test_set_inputs.csv` and `examples/benchmark/test_set_reference.npz`
- The font Liberation Sans. If it is not installed, the script uses DejaVu Sans, which comes with matplotlib.

```sh
python tools/make_figures.py
```

The SVG files hold the text as outlines, so every browser shows the same text.

## Same output on each run

The SVG files have no date, and the element IDs are fixed. With matplotlib 3.11.2 and the fonts above, the two scripts give the files in `docs/assets/` byte for byte.

## PNG files

The scripts do not write `isompd-logo.png` and `isompd-icon.png`. To make them from the SVG files, use `rsvg-convert` (librsvg):

```sh
rsvg-convert -w 1400 docs/assets/isompd-logo.svg -o docs/assets/isompd-logo.png
rsvg-convert -w 512 docs/assets/isompd-icon.svg -o docs/assets/isompd-icon.png
```

These commands give the same images as the PNG files in `docs/assets/`.
