# Guides

IsoMPD needs simulation results of each gas as inputs. `isompd fit` converts the predicted isotherms into an isotherm model for a process simulator.

## Prepare the inputs

| File | Content |
| --- | --- |
| [inputs.md](inputs.md) | Inputs of each gas, mass of the simulation cell, geometric descriptors, simulation settings of the training data, RASPA reader, and columns of the input table. |
| [examples/raspa/README.md](../../examples/raspa/README.md) | RASPA 2 input templates for the Widom insertion and the saturation GCMC simulation. |

## Use the predictions in a process model

| File | Content |
| --- | --- |
| [process-simulators.md](process-simulators.md) | Extended Langmuir fit and its weighting, the command `isompd fit`, files for Aspen Adsorption, gPROMS, and MATLAB, and limits of the fitted model. |

## Use the app

| File | Content |
| --- | --- |
| [app.md](app.md) | The browser app (`isompd app`): inputs, RASPA files, isotherms, fitted isotherm model, and files for Aspen Adsorption and MATLAB. |

The [model card](../model-card.md) gives the errors and the limits of the models.
