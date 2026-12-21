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

Initializes the internal field of all turbulence fields found in the latest time directory from the local velocity, a turbulence intensity `I` (default 0.05) and a turbulent viscosity ratio νt/ν (default 10):

| Field | Value |
|---|---|
| `k` | 1.5·I²·max(\|U\|, U_min)² |
| `nut` | (νt/ν)·ν |
| `epsilon` | Cμ·k²/νt |
| `omega` | k/νt |
| `nuTilda` | χ·ν with χ⁴/(χ³+c_v1³) = νt/ν (Spalart-Allmaras) |
| `R` | ⅔·k·**I** |

The boundary conditions are left unchanged. The viscosity ν is read from `constant/transportProperties` or `constant/physicalProperties`, unless `-nu` is given. U_min defaults to 1 % of the maximum velocity magnitude and keeps the turbulence quantities positive in stagnant regions. The switches `-k`, `-epsilon`, `-omega`, `-nut`, `-nuTilda` and `-R` exclude the respective field.

With `-wallCells`, the cells next to wall patches and the face values on the walls are additionally set consistent with the log law. The friction velocity is estimated from the tangential near-wall velocity relative to the wall, assuming a constant y⁺ (`-yPlus`, default 300). Here y is the wall distance of the cell centre, κ = 0.41 and E = 9.8:

| Field | Wall nearest cell | Wall face |
|---|---|---|
| u_τ | κ·\|U_t\|/ln(E·y⁺) | |
| `k` | u_τ²/√Cμ | same |
| `epsilon` | u_τ³/(κ·y) | same |
| `omega` | u_τ/(√Cμ·κ·y) | same |
| `nut` | κ·u_τ·y | ν·(y⁺_w·κ/ln(E·y⁺_w) − 1), with y⁺_w = u_τ·y/ν (0 in the viscous sublayer) |
| `nuTilda` | from νt as above | unchanged |
| `R` | ⅔·k·**I** | same |

Cells with several wall faces get the average. Face values are written only for patch fields of a wall function type (`*WallFunction*`); other wall conditions, such as `fixedValue 0`, are kept.

With `-smooth <n>`, every initialized quantity is smoothed by n sweeps of a Laplacian filter, which interpolates to the faces and averages back to the cells. During the smoothing, the boundaries act as zero-gradient, and coupled and processor patches exchange values. With `-wallCells`, the wall nearest cells stay fixed, so their log-law values blend smoothly into the interior. Each quantity is smoothed on its own, so after smoothing, epsilon and omega are no longer exactly consistent with k and νt.

```bash
initializeTurbulenceFields [-I <I>] [-nutByNu <ratio>] [-nu <nu>] [-Umin <U>] \
    [-wallCells [-yPlus <y+>]] [-smooth <n>] \
    [-k] [-epsilon] [-omega] [-nut] [-nuTilda] [-R] [-parallel]
```

The toolkit calls it after the potential flow initialization (`runPotentialFoam`, i.e. `run/potentialinit`), so that the turbulence fields match the potential flow velocity field.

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
