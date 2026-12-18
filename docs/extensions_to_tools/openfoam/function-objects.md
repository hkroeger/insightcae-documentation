# Function Objects

## calculateTotalPressure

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

## extendedForces

**Library:** `libextendedForcesFunctionObject.so`

An extension of the standard `forces` function object. In addition to the integrated forces and moments, it writes the force distributions as the volume fields `pressureForce` and `viscousForce`, which can be visualized on the walls. It accepts all entries of `forces`, plus:

| Entry | Description |
|---|---|
| `maskField` | name of a field; only faces where the mask is above the threshold are integrated |
| `maskThreshold` | threshold for `maskField` |
| `phase` | name of a phase for multiphase cases (default: none) |

The resulting force is registered under the name of the function object, so that other extensions can use it, e.g. the thrust definitions of [extendedRigidBodyMotion](fvoptions.md#extendedrigidbodymotion). Available in the toolkit as the case element `extendedForces`; its output is also evaluated by the workbench progress display.

## faceQualityMarker and interfaceMarker

**Library:** `libnumericsFunctionObjects.so`

These two function objects compute **blending factors**: surface fields with values between 0 and 1 that mark faces where the discretization should be more robust. The `local*` [discretization schemes](schemes.md#discretization-schemes) read these fields and switch to a more stable scheme where the factor is low.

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

## provideFields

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

## rangeWeightField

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

## restartWrite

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

## scalarTransport2

**Library:** `libscalarTransport2FunctionObject.so` · **Versions:** OpenFOAM+, ESI v1806 and newer

A copy of OpenFOAM's `scalarTransport` function object with one addition: the flux is multiplied by the factor `phimult` (default 1). All other entries are those of `scalarTransport` (`field`, `phi`, `rho`, `nut`, `D`, `alphaD`, `alphaDt`, `bounded01`, `nCorr`, `resetOnStartUp`, `schemesField`, `fvOptions`).

## scaledField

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

## wallDistance

**Library:** `libwallDistance.so`

Writes the wall distance (`wallDistance`) and its gradient (`wallDistanceGradient`). No entries.

## writeData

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

The toolkit adds this function object to every case; see [Controlling Running Cases](../../workflow_automation/openfoam-apps.md#controlling-running-cases).

## zoneBalance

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
