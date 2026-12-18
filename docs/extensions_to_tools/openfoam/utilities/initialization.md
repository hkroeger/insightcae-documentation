# Initialization

## applyBL

Applies a 1/7 power-law boundary layer to the velocity in the cells next to walls, and recomputes `phi` and, for RAS models, `k`, `epsilon` and, if present, `omega` and `nuTilda`.

```bash
applyBL -ybl <thickness> [-writenut]
applyBL -Cbl <coefficient> [-writenut]   # thickness = coefficient × mean wall distance
```

## flashInit

**Versions:** ESI v1806 and newer

Initializes a `reactingTwoPhaseEulerFoam` case for flash boiling from an incompressible precursor solution (`U` and kinematic `p`, e.g. from `simpleFoam`) and a saturation curve in a CSV file (p, T_sat and optionally h_fg). It writes the phase fractions, velocities, temperatures, `p` and `p_rgh`. The flash quality follows a simplified Rayleigh model. If the precursor mesh differs from the target mesh, the fields are mapped.

```bash
flashInit <precursorCase> <satCurve.csv> -pRef <Pa> -T <K> [-mode flash|saturated] [options]
```

Further options set the phase names, the fluid properties (`-cpl`, `-hfg`, `-rhoLiquid`, `-rhoGas`), the mapping method and the iteration controls.

## initializeTurbulenceFields

Initializes the turbulence fields from the local velocity, a turbulence intensity `I` and a length scale `L`: k = 1.5·I²·|U|², ε = Cμ^0.75·k^1.5/L, ω = √k/(Cμ^0.75·L), νt = Cμ·k²/ε. Only the fields selected by the flags are overwritten.

```bash
initializeTurbulenceFields <I> <L> [-k] [-epsilon] [-omega] [-nut]
```

Used by the toolkit to initialize RANS cases.

## perturbU

Initializes the velocity of a channel or pipe flow as a laminar profile with near-wall streaks (after Schoppa & Hussain), so that the transition to turbulence in LES and DNS starts quickly. It uses the wall distance and the viscosity from `transportProperties`. If `U` already contains fluctuations, it only rescales `U` to the bulk velocity.

```bash
perturbU <Re_tau> '<Ubulk vector>'
```

Used by the channel and pipe flow test case analyses.

## randomizeVelocity

Adds smoothed random fluctuations of the given RMS value to `U`.

```bash
randomizeVelocity <RMS>
```

## setProfile

Sets the internal field of a scalar or vector field from a [FieldDataProvider](../support-libraries.md#fielddataprovider) expression, evaluated at the cell centres.

```bash
setProfile U 'linearProfile (0 0 0) (0 1 0) "umean.txt"' [-t <time>]
```

## setVortexVelocity

Sets the boundary values of a potential vortex with circulation Γ around an axis parallel to z through a given centre: on all patches with a fixed velocity, U = Γ/(2πr) in circumferential direction. On these patches, the pressure condition is changed to a fixed gradient that matches the radial pressure gradient of the vortex. `U` and `p` are written.

```bash
setVortexVelocity <Gamma> '(x y z)'   # circulation, centre point
```

## sharpenAlpha

Sets a phase fraction field to 1 where it is above 0.5 and to 0 elsewhere.

```bash
sharpenAlpha [-alphaName alpha.phase1]
```

## SRFinit

**Versions:** OpenFOAM 2.3.x, OpenFOAM+, ESI v1806 and newer

Initializes the relative velocity `U` of a single-rotating-frame case in the internal field and on the given inlet patches as the negative frame velocity, i.e. fluid at rest in the absolute frame.

```bash
SRFinit '(inlet.*)' [-Uname U]
```
