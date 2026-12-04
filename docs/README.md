# Documentation

These pages give the inputs of IsoMPD, the export of the predicted isotherms to process simulators, and the accuracy and limits of the models. Start with the [README](../README.md) for the installation and a first prediction. The [examples](../examples/README.md) give scripts and input files for each task.

## Folders

```text
docs/
├── README.md                   this index
├── model-card.md               training data, errors, limits, and computational cost of the models
├── guides/                     prepare the inputs and export isotherm models
│   ├── README.md               list of the guides
│   ├── inputs.md               inputs, simulation settings, RASPA reader, and columns of the input table
│   ├── process-simulators.md   isotherm-model fit and export
│   └── app.md                  the browser app (isompd app)
└── assets/                     logo, icon, and figures
```

The folder [guides](guides/README.md) has a README that lists its files.

## Prepare the inputs

| Document | What you find there |
| --- | --- |
| [Inputs](guides/inputs.md) | Inputs of each gas, mass of the simulation cell, geometric descriptors, simulation settings of the training data, RASPA reader, and columns of the input table. |
| [RASPA templates](../examples/raspa/README.md) | RASPA 2 input files for the Widom insertion and the saturation GCMC simulation, and how to set the simulation cell. |
| [Example input table](../examples/quickstart/example_inputs.csv) | CSV with one row per MOF, in the format of `isompd batch` and `isompd fit`. |

## Predict the isotherms

| Document | What you find there |
| --- | --- |
| [README](../README.md) | Installation, a first prediction in Python, the command `isompd batch`, the models, and the two model sets `full` and `article`. |
| [App](guides/app.md) | The browser app: enter the inputs or read RASPA files, see the isotherms, and download the isotherm model for Aspen Adsorption and MATLAB. |
| [Examples](../examples/README.md) | The quick start, the screening example for a vacuum-temperature swing, the RASPA templates, and the test set of the article. |

## Use the predictions in a process model

| Document | What you find there |
| --- | --- |
| [Isotherm models for process simulators](guides/process-simulators.md) | Extended Langmuir fit and its weighting, the command `isompd fit`, files for Aspen Adsorption, gPROMS, and MATLAB, and limits of the fitted model. |

## Know the accuracy and the limits

| Document | What you find there |
| --- | --- |
| [Model card](model-card.md) | Purpose, training data, errors at 298 K and other temperatures, process-relevant quantities, limits, computational cost, distance to the training data, and model files. |

## Reproduce or retrain

| Document | What you find there |
| --- | --- |
| [Test-set benchmark](../examples/benchmark/reproduce_test_set.py) | Script that calculates the test-set errors of the article from the packaged models of the set `article`. |
| [Training](../training/README.md) | The scripts that train the models from the data record, and the files that they read. |
| [Analysis](../analysis/README.md) | The evaluation chain of the article and one folder per study, with the tables behind the figures and tables of the article. |
| [Tools](../tools/README.md) | The scripts that draw the logo and the figures in `assets/`. |

## Figures and logo

The folder [assets](assets) contains the logo (`isompd-logo.svg`, `isompd-logo.png`) and the icon (`isompd-icon.svg`, `isompd-icon.png`). It also contains the figure of the inputs and outputs (`workflow.svg`) and the figure of the computational cost (`speedup.svg`). The README shows the logo and the two figures.
