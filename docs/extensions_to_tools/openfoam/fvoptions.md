# fvOptions and Rigid Body Motion

## constantPressureGradientExplicitSource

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

## enforceFarFieldVelocity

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

## limitEnergyField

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

## limitField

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

## SRFoption

**Library:** `libSRFoption.so` · **Versions:** OpenFOAM 2.3.x, ESI v1806 and newer

Adds the source terms of a single rotating frame (SRF) to the momentum equation, so that standard solvers (not only the SRF solvers) can compute in a rotating frame. The rotation is configured in `constant/SRFProperties` as usual; the fvOption has no entries of its own. Used by the toolkit's case element of the same name.

## volumeDrag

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

## extendedRigidBodyMotion

**Library:** `libextendedRigidBodyMotion.so` · **Versions:** OpenFOAM+, ESI v1806 and newer

A mesh-motion solver for `dynamicMeshDict`, based on OpenFOAM's `rigidBodyMotion`, with additions for ship and vehicle simulations:

- the forces on each body come from an [extendedForces](function-objects.md#extendedforces) function object,
- additional thrust forces (`directThrustForces`) can be applied at given points, defined with the [force expressions](support-libraries.md#forcesources) of the `forceSources` library,
- bodies can move relative to each other (`relativeMovingBodies`),
- MRF zones can follow the motion of a body (`MRFZones`, each with `zone` and `coordinateSystemName`),
- a constant speed of the reference system (`referenceSystemSpeed`) and a ramp at the start (`rampDuration`),
- the mesh is morphed between `innerDistance` and `outerDistance` around each body.

The library also contains the velocity boundary condition `movingRotatingWallVelocity` (ESI only), for walls that move with a body and rotate with an MRF zone: U = U_mesh + Ω × (x − origin), with Ω and the origin taken from the MRF zone given in the entry `MRFZone`.

The toolkit's rigid body motion case element writes the configuration of this solver.

## prescribedVelocity Restraint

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
