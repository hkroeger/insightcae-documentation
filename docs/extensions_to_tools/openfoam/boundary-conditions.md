# Boundary Conditions

## extendedFixedValue

**Library:** `libextendedFixedValueBC.so` · **Fields:** scalar, vector, symmTensor, tensor

The `extendedFixedValue` boundary condition uses a [FieldDataProvider](support-libraries.md#fielddataprovider) to apply the provided values as a Dirichlet boundary condition. The values can be uniform or non-uniform, steady or time-dependent, and can come from profiles or VTK files.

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

The `source` entry defines the FieldDataProvider input (see [FieldDataProvider](support-libraries.md#fielddataprovider) for its syntax). The `value` entry needs to be present, but is replaced by the evaluated values when the solver starts.

Optionally, the values of a velocity boundary condition can be rescaled to match a given flow rate or mean value:

| Entry | Effect |
|---|---|
| `rescale massFlow; massFlow <kg/s>; rhoName rho;` | scale to the given mass flow |
| `rescale volumeFlow; volumeFlow <m³/s>;` | scale to the given volume flow |
| `rescale average; average <value>;` | scale to the given mean value |

The toolkit uses this boundary condition whenever boundary values are given as field data.

## finiteAreaExtendedFixedValue

**Library:** `libfiniteAreaExtendedFixedValueBC.so` · **Fields:** finite-area scalar, vector, symmTensor, tensor · **Versions:** ESI v2112, v2506, v2606

The finite-area variant of [extendedFixedValue](#extendedfixedvalue), for `faPatch` fields. Its type name is also `extendedFixedValue`; the entries are `source` and `value`. Rescaling is not available.

## mappedWithSwirl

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

## pressureOutletUniformVelocity

**Library:** `libpressureOutletUniformVelocity.so` · **Fields:** vector · **Versions:** ESI v2112, v2506, v2606

A velocity condition for pressure outlets, derived from `pressureInletVelocity`. The normal component is uniform and equal to the patch-averaged flux velocity; the tangential component has zero gradient. Entries: `phi`, `rho` (as in `pressureInletVelocity`) and `value`.

Used by the toolkit's pressure outlet boundary condition.

## timeVaryingFixedMeanValue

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

## totalPressureLoss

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

## Further Boundary Conditions

These boundary conditions are part of other libraries and described there:

- `hybridOmegaWallFunction2` and `nutHybridWallFunction2`: wall functions in [kOmegaSST2](turbulence-models.md#komegasst2)
- `movingRotatingWallVelocity`: wall velocity of a moving body with a rotating MRF zone, in [extendedRigidBodyMotion](fvoptions.md#extendedrigidbodymotion)
