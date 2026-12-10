# Extensions to Backend Tools

## OpenFOAM

InsightCAE bundles a number of extensions to OpenFOAM: boundary conditions, function objects, fvOptions, turbulence models, discretization schemes, solvers and command line utilities. Cases created by the toolkit use them automatically. They can also be used in hand-made cases.

The extensions are built separately for each OpenFOAM installation found at build time. Some of them exist only for certain OpenFOAM versions; this is noted in their sections. Version names follow the forks: "ESI" stands for OpenFOAM-ESI (openfoam.com), "OpenFOAM 2.x" for the old versions of the OpenFOAM Foundation, "foam-extend" for foam-extend.

To use a boundary condition, function object, fvOption, scheme or turbulence model in a case, load its library in `system/controlDict`:

```cpp
libs ( "libextendedFixedValueBC.so" "libzoneBalance.so" );
```

The library names are given in the sections below. The command line utilities are available as soon as the InsightCAE environment and the OpenFOAM environment are loaded.

### Boundary Conditions

#### extendedFixedValue

**Library:** `libextendedFixedValueBC.so` · **Fields:** scalar, vector, symmTensor, tensor

The `extendedFixedValue` boundary condition uses a [FieldDataProvider](#fielddataprovider) to apply the provided values as a Dirichlet boundary condition. The values can be uniform or non-uniform, steady or time-dependent, and can come from profiles or VTK files.

```cpp
boundary
{
   dirichletPatch
   {
      type extendedFixedValue;
      source uniform 3;
      value uniform 3;
   }
}
```

The `source` entry defines the FieldDataProvider input (see [FieldDataProvider](#fielddataprovider) for its syntax). The `value` entry needs to be present, but is replaced by the evaluated values when the solver starts.

Optionally, the values of a velocity boundary condition can be rescaled to match a given flow rate or mean value:

| Entry | Effect |
|---|---|
| `rescale massFlow; massFlow <kg/s>; rhoName rho;` | scale to the given mass flow |
| `rescale volumeFlow; volumeFlow <m³/s>;` | scale to the given volume flow |
| `rescale average; average <value>;` | scale to the given mean value |

The toolkit uses this boundary condition whenever boundary values are given as field data.

#### finiteAreaExtendedFixedValue

**Library:** `libfiniteAreaExtendedFixedValueBC.so` · **Fields:** finite-area scalar, vector, symmTensor, tensor · **Versions:** ESI v2112, v2506, v2606

The finite-area variant of [extendedFixedValue](#extendedfixedvalue), for `faPatch` fields. Its type name is also `extendedFixedValue`; the entries are `source` and `value`. Rescaling is not available.

#### mappedWithSwirl

**Library:** `libmappedWithSwirl.so` · **Fields:** vector · **Versions:** OpenFOAM 2.3.x

A velocity boundary condition for `mapped` patches. It maps the velocity like the standard mapped condition and then scales the tangential component, so that the swirl number S = Σ(w·u·r·A) / Σ(u²·A) matches a target value.

```cpp
inlet
{
    type    mappedWithSwirl;
    p0      (0 0 0);   // point on the swirl axis
    ax      (0 0 1);   // swirl axis
    S_targ  0.3;       // target swirl number
    // plus the usual entries of the mapped condition
}
```

#### pressureOutletUniformVelocity

**Library:** `libpressureOutletUniformVelocity.so` · **Fields:** vector · **Versions:** ESI v2112, v2506, v2606

A velocity condition for pressure outlets, derived from `pressureInletVelocity`. The normal component is uniform and equal to the patch-averaged flux velocity; the tangential component has zero gradient. Entries: `phi`, `rho` (as in `pressureInletVelocity`) and `value`.

Used by the toolkit's pressure outlet boundary condition.

#### timeVaryingFixedMeanValue

**Library:** `libfixedMeanValueBC.so` · **Fields:** all · **Versions:** OpenFOAM 2.1.x to 2.3.x, OpenFOAM+, foam-extend 3.2 and 4.1

Fixes the mean value of a field on a patch while its profile follows the internal field: the patch value is set to `meanValue(t) − average(patchInternal) + patchInternal`. The mean value can be time-dependent. OpenFOAM-ESI v1806 and newer have their own `fixedMean` condition, so the library isn't built for them.

```cpp
outlet
{
    type       timeVaryingFixedMeanValue;
    meanValue  constant 0;   // Function1 (time-dependent mean value)
    value      uniform 0;
}
```

#### totalPressureLoss

**Library:** `libtotalPressureLossBC.so` · **Fields:** scalar (pressure)

A variant of the `totalPressure` condition with a local loss coefficient. For inflow, the dynamic pressure term is multiplied by (1 + Cd). Cd is a per-face value that is read from `constant/boundaryData/<patch>/points` and `constant/boundaryData/<patch>/<time>/Cd` and interpolated onto the patch.

```cpp
inlet
{
    type    totalPressureLoss;
    p0      uniform 0;   // total pressure (field)
    gamma   1;
    U       U;           // optional, default U
    phi     phi;         // optional, default phi
    rho     none;        // optional
    psi     none;        // optional
    value   uniform 0;
}
```

#### Further Boundary Conditions

These boundary conditions are part of other libraries and described there:

- `hybridOmegaWallFunction2` and `nutHybridWallFunction2`: wall functions in [kOmegaSST2](#komegasst2)
- `movingRotatingWallVelocity`: wall velocity of a moving body with a rotating MRF zone, in [extendedRigidBodyMotion](#extendedrigidbodymotion)

### Function Objects

#### calculateTotalPressure

**Library:** `libcalculateTotalPressure.so`

Computes and writes the total pressure field `pTotal = pAmbient + p·ρ + ½ρ|U|²`. If `p` is a kinematic pressure, it is multiplied by the density; with `rhoName rhoInf`, the constant density `rhoInf` is used.

```cpp
totalPressure
{
    type      calculateTotalPressure;
    libs      ("libcalculateTotalPressure.so");
    pAmbient  0;      // Pa, default 0
    pName     p;
    UName     U;
    rhoName   rhoInf; // or the name of a density field
    rhoInf    1000;
}
```

Used by the toolkit's case element of the same name.

#### extendedForces

**Library:** `libextendedForcesFunctionObject.so`

An extension of the standard `forces` function object. In addition to the integrated forces and moments, it writes the force distributions as the volume fields `pressureForce` and `viscousForce`, which can be visualized on the walls. It accepts all entries of `forces`, plus:

| Entry | Description |
|---|---|
| `maskField` | name of a field; only faces where the mask is above the threshold are integrated |
| `maskThreshold` | threshold for `maskField` |
| `phase` | name of a phase for multiphase cases (default: none) |

The resulting force is registered under the name of the function object, so that other extensions can use it, e.g. the thrust definitions of [extendedRigidBodyMotion](#extendedrigidbodymotion). Available in the toolkit as the case element `extendedForces`; its output is also evaluated by the workbench progress display.

#### faceQualityMarker and interfaceMarker

**Library:** `libnumericsFunctionObjects.so`

These two function objects compute **blending factors**: surface fields with values between 0 and 1 that mark faces where the discretization should be more robust. The `local*` [discretization schemes](#discretization-schemes) read these fields and switch to a more stable scheme where the factor is low.

`faceQualityMarker` marks bad faces in the mesh. It is evaluated once at the start (and after mesh changes):

```cpp
qualityMarker
{
    type                     faceQualityMarker;
    libs                     ("libnumericsFunctionObjects.so");
    blendingFieldNames       (UBlendingFactor);
    markNonOrthFaces         true;   // between lower/upperNonOrthThreshold (35/65 deg)
    markSkewFaces            true;
    markHighAspectFaces      true;   // aspectThreshold 500
    markLowQualityTetFaces   true;
    markWarpedFaces          false;
    markConcaveFaces         false;
    markVelocityPeaks        false;
    smoothMarkerField        true;
}
```

`interfaceMarker` computes a blending factor that peaks at the free surface of a VOF simulation (where the phase fraction is about 0.5). Entries: `phaseFieldName` (default `alpha1`), `blendingFieldNames`.

The toolkit's numerics case elements for buoyant solvers use `faceQualityMarker`.

#### provideFields

**Library:** `libprovideFields.so` · **Versions:** ESI v1806 and newer

Reads volume fields from the time directory and keeps them registered during the run, so that other function objects or fvOptions can use them. It can also create constant scalar fields.

```cpp
fields
{
    type     provideFields;
    libs     ("libprovideFields.so");
    readFields ( UMean pMean );
    createScalarFields
    {
        heatSource { value 0; dimensions [0 2 -3 0 0 0 0]; }
    }
}
```

#### rangeWeightField

**Library:** `librangeWeightField.so` · **Versions:** ESI v1806 and newer

Creates a scalar field which is 1 where a source field lies between `min` and `max`, and 0 elsewhere. Optionally, the result is multiplied by another field. Useful to restrict an evaluation to a region, e.g. a temperature range.

```cpp
hotRegion
{
    type              rangeWeightField;
    libs              ("librangeWeightField.so");
    sourceFieldName   T;
    min               350;
    max               400;
    outputFieldName   hotWeight;
    multiplyFieldName "";      // optional
}
```

#### restartWrite

**Library:** `librestartWrite.so`

Writes additional time directories at a fixed interval of wall-clock time, independent of the configured write interval, and deletes older restart directories. This makes it possible to restart long runs after a crash without writing many time steps.

```cpp
restart
{
    type              restartWrite;
    libs              ("librestartWrite.so");
    clockTimeInterval 600;   // seconds, default 600
    nKeep             2;     // number of restart directories to keep, default 2
}
```

The toolkit adds it when the parameter for restart writes is set in the numerics settings.

#### scalarTransport2

**Library:** `libscalarTransport2FunctionObject.so` · **Versions:** OpenFOAM+, ESI v1806 and newer

A copy of OpenFOAM's `scalarTransport` function object with one addition: the flux is multiplied by the factor `phimult` (default 1). All other entries are those of `scalarTransport` (`field`, `phi`, `rho`, `nut`, `D`, `alphaD`, `alphaDt`, `bounded01`, `nCorr`, `resetOnStartUp`, `schemesField`, `fvOptions`).

#### scaledField

**Library:** `libscaledField.so` · **Versions:** ESI v1806 and newer

Sets a field to a time-dependent multiple of a base field read from disk: `result = multiplier(t) × baseField`. The base field is a volVectorField; the result can be a volVectorField or a flux field.

```cpp
scaledU
{
    type             scaledField;
    libs             ("libscaledField.so");
    baseField        U0;
    multiplier       table ((0 0) (10 1));   // Function1
    resultFieldName  U;
}
```

#### wallDistance

**Library:** `libwallDistance.so`

Writes the wall distance (`wallDistance`) and its gradient (`wallDistanceGradient`). No entries.

#### writeData

**Library:** `libwriteData.so`

Watches the case directory for signal files. If a file named `fileName` appears, the solver writes the current time step immediately; if `fileNameAbort` appears, it writes and then stops. The signal file is removed afterwards.

```cpp
writeNow
{
    type           writeData;
    libs           ("libwriteData.so");
    fileName       "wnow";
    fileNameAbort  "wnowandstop";
}
```

The toolkit adds this function object to every case; see [Controlling Running Cases](../workflow_automation/openfoam-apps.md#controlling-running-cases).

#### zoneBalance

**Library:** `libzoneBalance.so`

Computes the net inflow of a transported quantity into a cell selection: the flux `phi` across the boundary of the selection, multiplied by the given factor fields (e.g. `T` and `cp` for a heat balance). The result is written to `zonebalance.dat`.

```cpp
heatBalance
{
    type           zoneBalance;
    libs           ("libzoneBalance.so");
    fluxFieldName  phi;
    factorFields   ( T );
    cellSelection  cellSet;    // all | cellSet | threshold |
                               // highestValueVolumeFraction | aboveFractionOfMinimum
    cellSet        room;
}
```

The threshold-based selections take `thresholdScalarFieldName` plus `lowerThreshold`/`upperThreshold`, `volumeFraction` or `minimumFraction`, respectively. Used by the toolkit's case element of the same name.

### fvOptions and Rigid Body Motion

#### constantPressureGradientExplicitSource

**Library:** `libconstantPressureGradient.so` · **Versions:** OpenFOAM 2.2.x, 2.3.x, OpenFOAM+, ESI v1806 and newer

Adds a constant explicit source term to the given equations, e.g. to drive a periodic channel flow by a fixed pressure gradient.

```cpp
pressureGradient
{
    type        constantPressureGradientExplicitSource;
    selectionMode all;
    gradP       (1e-3 0 0);   // source per unit volume
    fieldNames  (U);
}
```

Used by the toolkit's case element of the same name.

#### enforceFarFieldVelocity

**Library:** `libenforceFarFieldVelocity.so` · **Versions:** OpenFOAM 2.3.x, ESI v1806 and newer

Blends the velocity towards a far-field velocity near the given patches: the weight is 1 at the patch and decreases linearly to 0 at `transitionDistance`. This suppresses reflections at far-field boundaries.

```cpp
farField
{
    type                       enforceFarFieldVelocity;
    farFieldPatches            (top sides);
    farFieldVelocityFieldName  UFarField;   // or "zero"
    transitionDistance         0.5;
    U                          U;
}
```

Used by the toolkit's case element of the same name.

#### limitEnergyField

**Library:** `liblimitEnergyField.so` · **Versions:** ESI v2112, v2506, v2606

Keeps the temperature between `Tmin` and `Tmax` in the energy equation. Where the temperature is outside the bounds, the equation rows are replaced by the enthalpy at the bound temperature, and after the solution both the energy and the temperature are clipped. This prevents negative temperatures in difficult flows.

```cpp
limitT
{
    type          limitEnergyField;
    selectionMode all;
    Tmin          200;
    Tmax          2000;
    phase         none;   // optional
}
```

#### limitField

**Library:** `liblimitField.so` · **Versions:** OpenFOAM+, ESI v1806 and newer

Limits a field after each solution of its equation. Scalars are clipped to [`min`, `max`]; for vectors and tensors, the magnitude is limited to `max`. The type name includes the field type: `scalarlimitField`, `vectorlimitField`, `sphericalTensorlimitField`, `symmTensorlimitField`, `tensorlimitField`.

```cpp
limitU
{
    type          vectorlimitField;
    selectionMode all;
    fieldName     U;
    max           100;
}
```

Used by the toolkit's case element for limiting quantities.

#### SRFoption

**Library:** `libSRFoption.so` · **Versions:** OpenFOAM 2.3.x, ESI v1806 and newer

Adds the source terms of a single rotating frame (SRF) to the momentum equation, so that standard solvers (not only the SRF solvers) can compute in a rotating frame. The rotation is configured in `constant/SRFProperties` as usual; the fvOption has no entries of its own. Used by the toolkit's case element of the same name.

#### volumeDrag

**Library:** `libvolumeDragfvOption.so` (source in `tools/volumeDrag`) · **Versions:** OpenFOAM 2.2.x, 2.3.x, OpenFOAM+, ESI v1806 and newer

Adds a drag source `−0.5·CD·|U|²/l` to the momentum equation in the selected cells, where `CD` is a vector of drag coefficients and `l` is the extent of the cell selection along `CD`. This represents objects that are not resolved by the mesh.

```cpp
drag
{
    type          volumeDrag;
    selectionMode cellZone;
    cellZone      obstacle;
    CD            (1.2 0 0);
}
```

Used by the toolkit's case element of the same name.

#### extendedRigidBodyMotion

**Library:** `libextendedRigidBodyMotion.so` · **Versions:** OpenFOAM+, ESI v1806 and newer

A mesh-motion solver for `dynamicMeshDict`, based on OpenFOAM's `rigidBodyMotion`, with additions for ship and vehicle simulations:

- the forces on each body come from an [extendedForces](#extendedforces) function object,
- additional thrust forces (`directThrustForces`) can be applied at given points, defined with the [force expressions](#forcesources) of the `forceSources` library,
- bodies can move relative to each other (`relativeMovingBodies`),
- MRF zones can follow the motion of a body (`MRFZones`, each with `zone` and `coordinateSystemName`),
- a constant speed of the reference system (`referenceSystemSpeed`) and a ramp at the start (`rampDuration`),
- the mesh is morphed between `innerDistance` and `outerDistance` around each body.

The library also contains the velocity boundary condition `movingRotatingWallVelocity` (ESI only), for walls that move with a body and rotate with an MRF zone: U = U_mesh + Ω × (x − origin), with Ω and the origin taken from the MRF zone given in the entry `MRFZone`.

The toolkit's rigid body motion case element writes the configuration of this solver.

#### prescribedVelocity Restraint

**Library:** `libextendedRigidBodyDynamics.so` · **Versions:** ESI v2112, v2506, v2606

A restraint for rigid body motion that drives the velocity of a body along `direction` towards a prescribed, time-dependent value with a PID controller. It can be used to tow a body at a given speed while the other degrees of freedom are free.

```cpp
restraints
{
    tow
    {
        type       prescribedVelocity;
        body       hull;
        direction  (1 0 0);
        velocity   constant 2.0;   // Function1
        p 1e4;  i 0;  d 0;
        relax      1;
    }
}
```

Used by the toolkit's six-DoF rigid body motion case element.

### Turbulence Models

#### kOmegaHe

**Library:** `libkOmegaHe.so` · **Type:** incompressible RAS model · **Versions:** OpenFOAM 2.2.x, 2.3.x

Hellsten's explicit algebraic Reynolds stress model (EARSM) based on k-ω, implemented after the NASA turbulence model resource ("EARSMko2005"). Selectable in the toolkit as a turbulence model.

#### kOmegaSST2

**Library:** `libkOmegaSST2.so` · **Type:** incompressible RAS model

The k-ω SST model after Menter & Esch (2001), with an optional curvature correction (`curvatureCorrection true;`, coefficients `cr1`, `cr2`, `cr3`; marked as not validated in the code). The other coefficients are those of the standard SST model.

The library also contains two wall functions:

- `hybridOmegaWallFunction2` (for `omega`): a hybrid wall function that blends between the viscous sublayer and the log layer, following the STAR-CD implementation. Entries: `Cmu` (0.09), `kappa` (0.41) and the field names `U`, `k`, `G`, `nu`, `nut`,
- `nutHybridWallFunction2` (for `nut`): the matching turbulent viscosity condition. Entries: `Cmu`, `kappa`, `E` (9.8).

Selectable in the toolkit as a turbulence model.

#### kOmegaSST3

**Library:** `libkOmegaSST3.so` · **Type:** incompressible RAS model · **Versions:** ESI v1806 and newer

A stand-alone copy of the standard k-ω SST model, including the options `F3`, `decayControl`, `kInf` and `omegaInf`. The toolkit's k-ω SST case element selects it on the OpenFOAM versions for which it is built.

### Discretization Schemes

Several of the schemes below take a **blending factor** field as an argument: a surface field with values between 0 and 1, computed for example by the [faceQualityMarker](#facequalitymarker-and-interfacemarker) function object. Where the factor is 1, the scheme behaves like its accurate base scheme; where it is lower, it blends towards a more robust one. This allows accurate schemes on good parts of the mesh and stable schemes on bad cells.

#### CICSAM

**Library:** `libCICSAM.so` · **Type:** interpolation scheme (scalar)

The CICSAM interface-capturing scheme for VOF simulations, as `CICSAM <k>` with 0 ≤ k ≤ 1, and `CICSAMDC <k>` in deferred-correction form (upwind-based).

```cpp
div(phi,alpha) Gauss CICSAM 0.5;
```

#### harmonic2

**Library:** `libharmonic2.so` · **Type:** interpolation scheme

Interpolates the harmonic mean of the owner and neighbour values to the face. No arguments.

#### leastSquares2

**Library:** `libleastSquares2.so` · **Type:** gradient scheme

A least-squares gradient that also works for degenerate cells: the least-squares matrix is inverted with a pseudo-inverse based on an eigen-decomposition (taken from foam-extend).

```cpp
grad(U) leastSquares2;
```

#### localBlendedBy

**Library:** `liblocalBlendedBy.so` · **Type:** interpolation scheme

Blends two interpolation schemes with a blending factor field: `b·scheme1 + (1−b)·scheme2`.

```cpp
div(phi,U) Gauss localBlendedBy UBlendingFactor linearUpwind grad(U) upwind;
```

#### localCellLimited and localFaceLimited

**Libraries:** `liblocalCellLimitedGrad.so`, `liblocalFaceLimitedGrad.so` · **Type:** gradient schemes

Variants of `cellLimited` and `faceLimited` in which the limiter coefficient is a local field, e.g. a blending factor. Where the field doesn't exist, `localCellLimited` limits everywhere. `localFaceLimited` clips the coefficient to [0.001, 1].

```cpp
grad(U) localCellLimited Gauss linear UBlendingFactor;
```

#### localLimited

**Library:** `liblocalLimitedSnGrad.so` · **Type:** snGrad scheme

A limited non-orthogonal correction, in which the limiter coefficient is multiplied by a local field.

```cpp
default localLimited UBlendingFactor 1;   // <field> [<snGrad scheme>] <coefficient 0..1>
```

The toolkit's numerics for buoyant solvers use `localLimited UBlendingFactor 1` together with `faceQualityMarker`.

#### localEulerDyM

**Library:** `liblocalEulerDyM.so` · **Type:** ddt scheme · **Versions:** ESI v1806 and newer

The `localEuler` scheme (local time stepping) with mesh-motion support, so that steady-state pseudo-transient runs can be performed on moving meshes.

#### reconCentral

**Library:** `libreconCentral.so` · **Type:** interpolation scheme (scalar, vector) · **Versions:** OpenFOAM 2.1.x to 2.3.x

A reconstructed central scheme after Jasak: the face value is the average of the gradient extrapolations from both sides of the face.

### Solvers

#### sonicMRFFoam

**Versions:** foam-extend 3.2 and 4.1

The transient solver `sonicFoam` for trans- and supersonic compressible flow, extended by MRF zones (`MRFZones`: Coriolis term, relative flux and boundary velocity correction). It also prints minimum, maximum and average of the thermodynamic fields after each time step. Used by the toolkit for unsteady compressible cases on foam-extend.

### Utilities

The command line utilities follow the usual OpenFOAM conventions: they work on the case in the current directory (or the one given with `-case`), and most of them accept the time selection options (`-time`, `-latestTime`, ...) and `-parallel`. Run any utility with `-help` for its exact options.

#### Initialization

##### applyBL

Applies a 1/7 power-law boundary layer to the velocity in the cells next to walls, and recomputes `phi` and, for RAS models, `k`, `epsilon` and, if present, `omega` and `nuTilda`.

```bash
applyBL -ybl <thickness> [-writenut]
applyBL -Cbl <coefficient> [-writenut]   # thickness = coefficient × mean wall distance
```

##### flashInit

**Versions:** ESI v1806 and newer

Initializes a `reactingTwoPhaseEulerFoam` case for flash boiling from an incompressible precursor solution (`U` and kinematic `p`, e.g. from `simpleFoam`) and a saturation curve in a CSV file (p, T_sat and optionally h_fg). It writes the phase fractions, velocities, temperatures, `p` and `p_rgh`. The flash quality follows a simplified Rayleigh model. If the precursor mesh differs from the target mesh, the fields are mapped.

```bash
flashInit <precursorCase> <satCurve.csv> -pRef <Pa> -T <K> [-mode flash|saturated] [options]
```

Further options set the phase names, the fluid properties (`-cpl`, `-hfg`, `-rhoLiquid`, `-rhoGas`), the mapping method and the iteration controls.

##### initializeTurbulenceFields

Initializes the turbulence fields from the local velocity, a turbulence intensity `I` and a length scale `L`: k = 1.5·I²·|U|², ε = Cμ^0.75·k^1.5/L, ω = √k/(Cμ^0.75·L), νt = Cμ·k²/ε. Only the fields selected by the flags are overwritten.

```bash
initializeTurbulenceFields <I> <L> [-k] [-epsilon] [-omega] [-nut]
```

Used by the toolkit to initialize RANS cases.

##### perturbU

Initializes the velocity of a channel or pipe flow as a laminar profile with near-wall streaks (after Schoppa & Hussain), so that the transition to turbulence in LES and DNS starts quickly. It uses the wall distance and the viscosity from `transportProperties`. If `U` already contains fluctuations, it only rescales `U` to the bulk velocity.

```bash
perturbU <Re_tau> '<Ubulk vector>'
```

Used by the channel and pipe flow test case analyses.

##### randomizeVelocity

Adds smoothed random fluctuations of the given RMS value to `U`.

```bash
randomizeVelocity <RMS>
```

##### setProfile

Sets the internal field of a scalar or vector field from a [FieldDataProvider](#fielddataprovider) expression, evaluated at the cell centres.

```bash
setProfile U 'linearProfile (0 0 0) (0 1 0) "umean.txt"' [-t <time>]
```

##### setVortexVelocity

Sets the boundary values of a potential vortex with circulation Γ around an axis parallel to z through a given centre: on all patches with a fixed velocity, U = Γ/(2πr) in circumferential direction. On these patches, the pressure condition is changed to a fixed gradient that matches the radial pressure gradient of the vortex. `U` and `p` are written.

```bash
setVortexVelocity <Gamma> '(x y z)'   # circulation, centre point
```

##### sharpenAlpha

Sets a phase fraction field to 1 where it is above 0.5 and to 0 elsewhere.

```bash
sharpenAlpha [-alphaName alpha.phase1]
```

##### SRFinit

**Versions:** OpenFOAM 2.3.x, OpenFOAM+, ESI v1806 and newer

Initializes the relative velocity `U` of a single-rotating-frame case in the internal field and on the given inlet patches as the negative frame velocity, i.e. fluid at rest in the absolute frame.

```bash
SRFinit '(inlet.*)' [-Uname U]
```

#### Field Manipulation and Mapping

##### convertPressure

Converts a pressure field between kinematic and static pressure, depending on the dimensions of the source field: kinematic = (p − p0)/ρ, static = p·ρ + p0 (optionally clipped). Both fields must exist; the target is overwritten.

```bash
convertPressure <fromField> <toField> <p0> <rho> [-pclip <min>] [-pclip_upper <max>] [-from_dim '<dimensions>']
```

##### expandBoundaryData

**Versions:** ESI v1806 and newer

Interpolates the data in `constant/boundaryData/<patch>/` (points and time directories, as used by `timeVaryingMappedFixedValue`) onto the faces of the patch at a given time, and writes it as the patch values of the field in the current time directory.

```bash
expandBoundaryData <field> <patch> <time>
```

##### fixInvalidValues

Repairs cells in which mapping failed. Cells whose indicator field is below a threshold are filled with the average of their valid neighbours, repeatedly until all are filled. This is applied to the indicator and to all listed fields. Optionally, the fields are smoothed afterwards.

```bash
fixInvalidValues <indicatorField> '(U p k)' [-threshold <value>] [-smooth <nIter>]
```

##### mapFieldsVTK

Maps data from a legacy VTK file onto the mesh: every field in the current time directory for which the VTK file contains a point array of the same name and size is overwritten where the cell centres lie inside the VTK dataset.

```bash
mapFieldsVTK <file.vtk> [-fieldMatching '((U velocity) (p pressure))'] [-createScalarFields '(T)']
```

`-fieldMatching` maps target fields to differently named VTK arrays; `-createScalarFields` creates empty scalar fields first, so that they can be filled.

##### rotateFields

Rotates all volume and surface fields of the current time directory. The mesh is not changed.

```bash
rotateFields -rotate '((1 0 0) (0 1 0))'
rotateFields -rollPitchYaw '(0 0 90)'
```

##### scaleField

Modifies a field in place: scale, add a constant, then clip from below and above.

```bash
scaleField <field> [-scale <factor>] [-add <value>] [-enforceLowerBound <value>] [-enforceUpperBound <value>]
```

##### smoothPressureField

Writes a copy `<p>_smooth` of the pressure field, whose values on the selected patches are smoothed by area-weighted averaging over neighbouring faces. The resulting patch force is printed after each iteration.

```bash
smoothPressureField '(hull.*)' [-pName p] [-nIter 10]
```

##### stripFieldValues

**Versions:** ESI v1806 and newer

Replaces the internal field and all patch values in the field files of a time directory by their arithmetic mean (`uniform`). This makes huge field files small, e.g. to keep a template case.

```bash
stripFieldValues <time> [-fields '(U p)']
```

#### Mesh Manipulation

##### correctAxisPoints

Moves all mesh points within a radial tolerance of an axis exactly onto that axis. This repairs axisymmetric meshes with points that are almost on the axis.

```bash
correctAxisPoints '(0 0 0)' '(1 0 0)' <tolerance>
```

##### flattenWedges

Projects the points of the two wedge patches of an axisymmetric mesh exactly onto planes through a point, so that they are perfectly flat. The average correction is printed.

```bash
flattenWedges '(0 0 0)' <wedgePatch1> <wedgePatch2>
```

Used by the toolkit.

##### refineWallLayerDist

Splits the cells next to a patch in wall-normal direction at given absolute distances from the wall, one after the other.

```bash
refineWallLayerDist <patch> '(0.001 0.002)' [-overwrite] [-useSet <cellSet>]
```

##### reorderPatches

**Versions:** OpenFOAM 2.3.x, OpenFOAM+, ESI v1806 and newer

Moves patches to new positions in the boundary list. Patches not listed keep their relative order.

```bash
reorderPatches '(inlet 0 outlet 1)' [-overwrite]
```

##### setupRigidBodyMotion

**Versions:** OpenFOAM+, ESI v1806 and newer

Sets the mesh to the current position of the bodies of an [extendedRigidBodyMotion](#extendedrigidbodymotion) solver, e.g. after an initial displacement was set in `dynamicMeshDict`, and writes the mesh. Overset meshes with several motion solvers are supported.

```bash
setupRigidBodyMotion [-region <name>]
```

##### unstretchMesh

Applies the inverse of the stretching done by [surfaceStretch](#surfacestretch) and [featureStretch](#featurestretch) to the mesh points, runs a mesh check and writes the mesh. Together, they allow meshing a geometry that is compressed in vertical direction around a waterline, which gives anisotropic cells near the free surface.

```bash
unstretchMesh <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```

#### Surface and Feature Edge Tools

##### eMesh2VTK

Converts an OpenFOAM feature edge file (`.eMesh`) into a legacy VTK file, e.g. for viewing in ParaView.

```bash
eMesh2VTK <file.eMesh> <file.vtk>
```

##### eMeshTransformPoints

Translates, rotates and/or scales the points of an `.eMesh` file.

```bash
eMeshTransformPoints <in.eMesh> <out.eMesh> [-translate '(x y z)'] [-rotate '(<from> <to>)'] [-scale '(sx sy sz)'] [-rollPitchYaw '(r p y)'] [-yawPitchRoll '(y p r)']
```

Used by the toolkit to transform feature edge files together with their geometry.

##### featureStretch

Applies the vertical stretching around a waterline (see [unstretchMesh](#unstretchmesh)) to an `.eMesh` file.

```bash
featureStretch <in.eMesh> <out.eMesh> <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```

##### generateEMesh

Imports a CAD file (e.g. STEP or IGES) with InsightCAD, discretizes its edges and writes them as an `.eMesh` file for `snappyHexMesh`.

```bash
generateEMesh <geometryFile> <out.eMesh> [-tolerance 1e-3]
```

##### surfaceBB

Prints the statistics of a surface file, including its bounding box.

```bash
surfaceBB <surfaceFile>
```

##### surfaceProjectLine

Projects equally spaced points of a line onto a surface along a direction and prints the hit points as pairs of axial coordinate and radial distance. Used to extract contours of bodies, e.g. hull outlines.

```bash
surfaceProjectLine <surfaceFile> '<start>' '<end>' <nPoints> '<projectionDirection>'
```

Used by the toolkit for geometry evaluation.

##### surfaceStretch

Applies the vertical stretching around a waterline (see [unstretchMesh](#unstretchmesh)) to a surface file.

```bash
surfaceStretch <in.stl> <out.stl> <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```

#### Evaluation

##### binningProfile

Divides the domain along an axis into bins and writes the area-weighted bin averages of fields on wall patches, selected patches and/or in the cell interior, to `postProcessing/binningProfile/<time>/`.

```bash
binningProfile '(1 0 0)' '(wallShearStress p)' [-p0 '(0 0 0)'] [-n 100] [-walls] [-patches '(hull.*)'] [-interior]
```

At least one of `-walls`, `-patches` or `-interior` must be given. Used by the toolkit, e.g. for wall shear stress profiles in the channel and flat plate test cases.

##### computeVectorPotential

`computeVectorPotential` reads a velocity field `U` and computes a vector potential `A`, whose curl reproduces the velocity:

```cpp
curl(A) = U
```

The vector potential is computed in the Coulomb gauge (`div(A) = 0`) by solving the vector Poisson equation

```cpp
laplacian(A) = -curl(U)
```

Optionally, a mean velocity field is subtracted first. The vector potential of the fluctuation `U - UMean` is computed then, e.g. for the analysis of LES results.

The result is written as a field `A` (dimension of velocity times length) into each processed time directory.

###### Usage

```cpp
computeVectorPotential [-UName U] [-UMeanName UMean] [-AName A] [-writeResidual] [time selection options] [-parallel]
```

Example: vector potential of the velocity fluctuation at the latest time:

```cpp
computeVectorPotential -latestTime -UMeanName UMean
```

The case does not need any entries for `A` in `fvSchemes` or `fvSolution`. If `fvSolution` contains a solver entry `A`, it is used for all linear solves. Otherwise PCG/DIC with a tolerance of 1e-10 is used.

###### Options

| Option | Default | Description |
|---|---|---|
| `-UName <name>` | `U` | name of the velocity field |
| `-UMeanName <name>` | none | name of a mean velocity field, which is subtracted from the velocity field before the computation. Time directories without this field are skipped. |
| `-AName <name>` | `A` | name of the vector potential field. If this field already exists in the time directory, its boundary conditions are used (see below). |
| `-writeResidual` | off | additionally write the field `curl(A) - U` as `<AName>_curlResidual` |
| `-noHarmonicCorrection` | off | disable the harmonic correction (see below) |
| `-harmonicPatches '(<names or regexps>)'` | all patches with Dirichlet conditions | restrict the harmonic correction fields to these patches. This reduces the effort for cases with many wall patches. |
| `-maxDefectIter <n>` | 30 | maximum number of defect correction iterations (see below). `0` disables the defect correction. |
| `-defectTol <tol>` | 1e-6 | tolerance of the defect correction (relative change of `A`) |
| `-maxOuterIter <n>` | 500 | maximum number of outer iterations of each Poisson solve |
| `-outerTol <tol>` | 1e-8 | tolerance of the outer iterations (relative change) |
| `-laplacianScheme '<scheme>'` | `Gauss linear corrected` | discretisation of the laplacian |
| `-solverLog` | off | print the performance of every linear solver call |

In addition, the usual time selection options (`-time`, `-latestTime`, `-noZero`, ...) and `-parallel` are available.

###### Boundary conditions

If the field `A` does not exist, the boundary conditions are created as follows:

* Constraint patches (`cyclic`, `cyclicAMI`, `processor`, `empty`, `wedge`, ...) get their constraint type.
* All other patches get a `directionMixed` condition with zero tangential value (`n x A = 0`) and zero normal gradient (`div(A) = 0` at the boundary). This is exact for impermeable boundaries like walls.
* Symmetry planes (`symmetryPlane`, `symmetry`) get the same `directionMixed` condition. The `symmetryPlane` condition would be wrong, because `A` is an axial vector: its tangential components are antisymmetric across a mirror plane.

On boundaries with in- or outflow (`U.n != 0`), the default conditions are not exact. The tangential value of `A` on these boundaries is determined by the velocity distribution and must be prescribed by the user. To do so, create a field `A` with suitable boundary conditions in the time directory (e.g. `fixedValue` with the correct tangential values). Its boundary conditions are then used.

Note: an `A` field written by a previous run of the tool also contains the boundary values of the harmonic correction. It is reused, if it is not deleted.

###### Periodic boundaries and harmonic correction

The solution of the Poisson equation with zero tangential wall values cannot represent a net flux through a pair of periodic patches. Examples are the bulk flow in a periodic channel or pipe and the swirl through the periodic sides of a rotational sector. This part of the velocity field is a potential flow (curl-free and divergence-free). It is restored by a least-squares fit of the remaining residual `U - curl(A)` with the curls of two kinds of correction fields:

* linear fields `M (x - x0)`, which are constructed such that they are periodic themselves. This means `M t = 0` for each translational periodic pair with separation `t`, and `M R = R M` for each rotational pair with rotation `R` about the centre `x0`. Wedge front/back patches and empty directions of 2D meshes are treated in the same way.
* harmonic fields (solutions of `laplacian(H) = 0`) with a tangential value of one coordinate direction on a single patch and zero on all others. They represent different constant values of the stream function on separate walls.

All correction fields satisfy the periodic constraints, so `A` remains periodic. The transformation of translational and rotational `cyclic` and `cyclicAMI` patches is determined from the patch geometry. This also works for decomposed cases, where the cyclic faces are distributed to `processorCyclic` patches.

A mean velocity along a direction which is periodic in all directions (e.g. a triply periodic box with a mean flow) cannot be represented by any periodic vector potential. In this case, the missing mean velocity is reported in a warning. If required, subtract it first using `-UMeanName`.

The correction fields are only constructed per patch. If separate walls are contained in a single patch (e.g. inner and outer cylinder of an annulus), the walls should be split into separate patches.

###### Defect correction

The compact laplacian and the Gauss curl (with linear interpolation) do not match exactly. For fields with a lot of content at grid scale (e.g. turbulent fluctuations from LES), this mismatch causes a significant error. It is removed by a defect correction. Each iteration computes the residual `r = U - curl(A)`, solves `laplacian(dA) = -curl(r)` with homogeneous boundary conditions and adds `dA` to `A`. The iteration is accelerated by Anderson mixing. For smooth fields, it converges within a few iterations. For LES fluctuation fields, the default of 30 iterations considerably reduces the residual. Each iteration costs one Poisson solution, so `-maxDefectIter` can be lowered if run time matters more.

###### Outer iterations

Each Poisson equation is solved component-wise (segregated). Some couplings between the components are treated explicitly: across rotational periodic patches, in the `directionMixed` conditions on inclined walls, and in the non-orthogonal correction. These are converged by outer iterations, accelerated by Anderson mixing, until the relative change falls below `-outerTol`. On 2D meshes, the component normal to the plane (the stream function) is solved as a separate scalar equation, since OpenFOAM does not solve the empty direction of vector equations.

###### Diagnostics

After the computation, the following quantities are reported:

* the relative residual `||curl(A) - U|| / ||U||` (volume-weighted L2 norm) and `max|curl(A) - U| / max|U|`
* the normalised divergence of `A` and of `U`. A large divergence of `U` limits the achievable accuracy, since only the divergence-free part of `U` can be represented by a vector potential.
* the mean of `curl(A) - U`

A warning is given for a relative residual above 1%. Typical causes:

* in- or outflow boundaries with default boundary conditions of `A`
* multiple walls within one patch
* a non-solenoidal velocity field
* strong content at grid scale

All curls and divergences are evaluated by the Gauss theorem with linear interpolation, independently of the case's `fvSchemes`.

##### minPatchPressure

(Source in `functionObjects/minPatchPressure`.) Reports, for each time, the pressure below which a given fraction of the patch area lies, i.e. a minimum pressure that ignores single outlier faces.

```bash
minPatchPressure <patch> <areaFraction>
```

Used by the toolkit for pressure evaluations on patches.

##### momentumBalance

Computes the momentum flux plus the pressure force through the boundary of a cell set, F = Σ(ρ·φ·U + p·Sf), and writes the boundary faces with their contributions to `<time>/<cellSet>_visualization.vtk`. The density field is used if it exists, otherwise the given density.

```bash
momentumBalance <cellSet> <rho>
```

##### movingProbes

Samples the pressure at probe points that move with a constant velocity (x = x0 + U·t) and writes one row per time step to a text file.

```bash
movingProbes '((0 0 0) (1 0 0))' '(5 0 0)' <outputFile>
```

##### patchArea

Prints the area, average normal and centroid of all patches matching a regular expression, and the totals.

```bash
patchArea 'hull.*'
```

Used by the toolkit and the internal pressure loss analysis.

##### projectedArea

Prints the area of the selected patches projected onto a plane normal to a direction, e.g. the frontal area for drag coefficients.

```bash
projectedArea '(hull.*)' '(1 0 0)'
```

Used by the numerical wind tunnel analysis for the reference area.

##### viscousForceProfile

Divides the walls along a direction into bins and writes the profile of the axial component of `viscousForce` and `viscousForceMean` to `postProcessing/viscousForceProfile/<time>/`.

```bash
viscousForceProfile '(1 0 0)' [-n 100]
```

##### volumeLosses

Computes the loss of total energy flux in volumes defined by closed STL surfaces: the integral of ρ·(½|U|² + p)·φ over the bounding faces. The per-face data is written to `<id>.csv`.

```bash
volumeLosses '((valve (valve.stl (0 0 1))))' <rho>   # (id (stlFile (outsidePoint)))
```

##### wallShearStressInter

Computes and writes the wall shear stress for incompressible or (with `-twoPhase <alphaField>`) two-phase VOF cases.

```bash
wallShearStressInter [-twoPhase alpha.water]
```

##### yPlusInter

Computes and writes `y+` on wall-function patches for two-phase VOF cases, together with the wall distance `y`.

```bash
yPlusInter
```

##### zoneExtrema

Prints the component-wise minimum and maximum of a vector field in a cell zone.

```bash
zoneExtrema U <cellZone>
```

Used by the toolkit for evaluations in zones.

### Support Libraries

#### additionalThermos

**Library:** `libadditionalThermos.so` (source in `tools/additionalThermos`) · **Versions:** ESI v2112, v2506, v2606

Adds a thermophysical model combination that OpenFOAM doesn't provide by default: `heRhoThermo` with `pureMixture`, `WLFTransport` (viscosity after Williams-Landel-Ferry, for polymer melts), `hConstThermo`, `icoPolynomial` and `sensibleEnthalpy`. The toolkit loads it in its case element for compressible single-phase thermophysical properties.

#### blockMeshProjectedSplineEdge

**Library:** `libblockMeshProjectedSplineEdge.so` (source in `tools/blockMeshProjectedSplineEdge`) · **Versions:** ESI v2112, v2506, v2606

Adds the edge type `projectSpline` to `blockMesh`: a spline through the given points, whose interior points are projected onto surfaces from the `geometry` section.

```cpp
edges
(
    projectSpline 0 1 ((0.5 0.1 0) (1.0 0.15 0)) (bladeSurface)
);
```

Load the library with `libs` in `blockMeshDict`. Used by the toolkit's block mesh templates, e.g. for propeller meshes.

#### consistentCurveSampleSet

**Library:** `libconsistentCurveSampleSet.so`

A sample set type `consistentCurve` for the `sets` section of sampling dictionaries, defined by a list of `points`. The toolkit uses it for line sampling.

#### FieldDataProvider

**Library:** `libfieldDataProvider.so`

The FieldDataProvider is a swiss-army-knife-like source for field data. It is used wherever field data is required as a parameter, e.g. in the [extendedFixedValue](#extendedfixedvalue) boundary condition and the [setProfile](#setprofile) utility.

The field data is described by a single line of text. The provided data can be steady or unsteady and homogeneous or inhomogeneous.

The syntax of the input line is:

```cpp
<provider type> [additional input for some provider types] <steady|unsteady>   <time instance 1 data>  <time instance 2 data> ...
```

The keywords `unsteady` or `steady` select whether the input is time dependent. The `steady` keyword is the default and can be omitted. For unsteady input, the time instance data is a pair of a scalar time value and the value data. In the steady case, only the value data is required.

The provider types are described below.

##### uniform

The value data is a single value.

```cpp
uniform (1 0 0)
```

##### nonuniform

The value data is a list of values. The required number of entries depends on the context in which the FieldDataProvider is used. For a boundary condition, for example, it needs to match the number of faces.

```cpp
nonuniform 7(0 0 0 1 1 2 3)
```

##### linearProfile

The value data is the name of a file which contains a table of coordinate/value pairs, one per row. Values between the rows are interpolated linearly.

This type requires additional input data:

1. the origin of the coordinate axis,
2. the direction of the coordinate axis.

For vector and tensor values, the table file needs to contain one column per component in addition to the first column, which contains the coordinate. The components are used as they are and are not transformed. For coordinates beyond the bounds of the table, the values at the bounds are used ("clamp" behaviour).

```cpp
linearProfile (0 0 0) (0 1 0) "$FOAM_CASE/umean.txt"
```

This defines a linear profile starting at the global origin, with the coordinate running along the y axis. The table file could look like this (for a vector field):

```cpp
1 0 0 0
0.9 1 0 0
-0.9 1 0 0
-1 0 0 0
```

##### radialProfile

Like `linearProfile`, but the coordinate is the radial distance from an axis. The additional input is the base point and the direction of the axis; the value data is the name of a table file with components vs. radius.

```cpp
radialProfile (0 0 0) (0 0 1) "$FOAM_CASE/U_vs_r.txt"
```

##### circumferentialProfile

The input for each instant is a file containing a table of components vs. angle. The coordinate system specification requires the base point, the axis direction and the direction of angle 0. For each face, the angle is computed, the values for that angle are interpolated from the table and applied to the boundary. Tensor values are transformed according to the angle.

```cpp
circumferentialProfile (0 0 0) (0 0 1) (1 0 0) steady "$FOAM_CASE/T_vs_phi.txt"
```

In this example, the coordinate system has its origin at (0 0 0), the axis points along the global Z direction and the angle 0 is along the global X direction. The profile points are read from the file `T_vs_phi.txt` in the case directory.

##### fittedProfile

Each component is given as a polynomial of the coordinate along an axis. The additional input is the origin and the direction of the axis; the value data is one list of polynomial coefficients per component, highest order first.

```cpp
fittedProfile (0 0 0) (0 1 0) (-1 0 1) (0) (0)   // Ux = 1 - y², Uy = Uz = 0
```

##### fitted2DProfile

Each component is the product of two polynomials in two coordinates t and u along two directions. The additional input is the origin and the two directions. For each component, two coefficient lists follow, for t and for u, each optionally preceded by a minimum and maximum, to which the coordinate is clipped before the polynomial is evaluated.

```cpp
fitted2DProfile (0 0 0) (0 1 0) (0 0 1)
   0 0.5 (-4 4 0)  (1)   // Ux = 4y - 4y² with y clipped to [0, 0.5], uniform in z
   (0) (0)               // Uy = 0
   (0) (0)               // Uz = 0
```

##### vtkField

The data is read from a VTK file and interpolated to the CFD grid. The VTK grid needs to coincide geometrically with the target CFD mesh. There may be many fields in the VTK dataset; the one to be used has to be specified. For symmetric tensors, `componentOrder VTK` selects the VTK component order instead of the OpenFOAM order (default `componentOrder OpenFOAM`).

```cpp
vtkField "$FOAM_CASE/data.vtk" "U"
```

#### forceSources

**Library:** `libforceSources.so`

A registry of named forces in a running simulation. Every [extendedForces](#extendedforces) function object registers its result here under its name. Where a force is needed as input, e.g. for the thrust of [extendedRigidBodyMotion](#extendedrigidbodymotion), it is given as an expression:

| Expression | Meaning |
|---|---|
| `constant (fx fy fz)` | a constant force |
| `lookup <name>` | the force registered under this name |
| `... minus <expression>` | subtract another force |
| `... multiplied <factor>` | multiply by a factor |
| `... relaxed <factor> (fx fy fz)` | under-relax over time, starting from the given vector |

For example, `lookup propellerForces multiplied -1 relaxed 0.3 (0 0 0)`.

#### globalCoordinateSystems

**Library:** `libglobalCoordinateSystems.so`

A registry of named coordinate systems in a running simulation, including the predefined `global` system. The bodies of [extendedRigidBodyMotion](#extendedrigidbodymotion) register their body-fixed systems here, so that thrust forces and MRF zones can be attached to a moving body by `coordinateSystemName`.

#### Libraries for Extension Developers

These libraries contain no user-selectable models; they are used to write the other extensions:

- `uniof`: header macros that hide the API differences between the supported OpenFOAM versions, plus the library `uniof_tools` with common helpers (e.g. boundary face search and a common base class for function objects),
- `globalRegistry`: header-only base classes for the registries of `forceSources` and `globalCoordinateSystems`.
