# Turbulence Models

## kOmegaHe

**Library:** `libkOmegaHe.so` · **Type:** incompressible RAS model · **Versions:** OpenFOAM 2.2.x, 2.3.x

Hellsten's explicit algebraic Reynolds stress model (EARSM) based on k-ω, implemented after the NASA turbulence model resource ("EARSMko2005"). Selectable in the toolkit as a turbulence model.

## kOmegaSST2

**Library:** `libkOmegaSST2.so` · **Type:** incompressible RAS model

The k-ω SST model after Menter & Esch (2001), with an optional curvature correction (`curvatureCorrection true;`, coefficients `cr1`, `cr2`, `cr3`; marked as not validated in the code). The other coefficients are those of the standard SST model.

The library also contains two wall functions:

- `hybridOmegaWallFunction2` (for `omega`): a hybrid wall function that blends between the viscous sublayer and the log layer, following the STAR-CD implementation. Entries: `Cmu` (0.09), `kappa` (0.41) and the field names `U`, `k`, `G`, `nu`, `nut`,
- `nutHybridWallFunction2` (for `nut`): the matching turbulent viscosity condition. Entries: `Cmu`, `kappa`, `E` (9.8).

Selectable in the toolkit as a turbulence model.

## kOmegaSST3

**Library:** `libkOmegaSST3.so` · **Type:** incompressible RAS model · **Versions:** ESI v1806 and newer

A stand-alone copy of the standard k-ω SST model, including the options `F3`, `decayControl`, `kInf` and `omegaInf`. The toolkit's k-ω SST case element selects it on the OpenFOAM versions for which it is built.
