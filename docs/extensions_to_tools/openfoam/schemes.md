# Discretization Schemes

Several of the schemes below take a **blending factor** field as an argument: a surface field with values between 0 and 1, computed for example by the [faceQualityMarker](function-objects.md#facequalitymarker-and-interfacemarker) function object. Where the factor is 1, the scheme behaves like its accurate base scheme; where it is lower, it blends towards a more robust one. This allows accurate schemes on good parts of the mesh and stable schemes on bad cells.

## CICSAM

**Library:** `libCICSAM.so` · **Type:** interpolation scheme (scalar)

The CICSAM interface-capturing scheme for VOF simulations, as `CICSAM <k>` with 0 ≤ k ≤ 1, and `CICSAMDC <k>` in deferred-correction form (upwind-based).

```cpp
div(phi,alpha) Gauss CICSAM 0.5;
```

## harmonic2

**Library:** `libharmonic2.so` · **Type:** interpolation scheme

Interpolates the harmonic mean of the owner and neighbour values to the face. No arguments.

## leastSquares2

**Library:** `libleastSquares2.so` · **Type:** gradient scheme

A least-squares gradient that also works for degenerate cells: the least-squares matrix is inverted with a pseudo-inverse based on an eigen-decomposition (taken from foam-extend).

```cpp
grad(U) leastSquares2;
```

## localBlendedBy

**Library:** `liblocalBlendedBy.so` · **Type:** interpolation scheme

Blends two interpolation schemes with a blending factor field: `b·scheme1 + (1−b)·scheme2`.

```cpp
div(phi,U) Gauss localBlendedBy UBlendingFactor linearUpwind grad(U) upwind;
```

## localCellLimited and localFaceLimited

**Libraries:** `liblocalCellLimitedGrad.so`, `liblocalFaceLimitedGrad.so` · **Type:** gradient schemes

Variants of `cellLimited` and `faceLimited` in which the limiter coefficient is a local field, e.g. a blending factor. Where the field doesn't exist, `localCellLimited` limits everywhere. `localFaceLimited` clips the coefficient to [0.001, 1].

```cpp
grad(U) localCellLimited Gauss linear UBlendingFactor;
```

## localLimited

**Library:** `liblocalLimitedSnGrad.so` · **Type:** snGrad scheme

A limited non-orthogonal correction, in which the limiter coefficient is multiplied by a local field.

```cpp
default localLimited UBlendingFactor 1;   // <field> [<snGrad scheme>] <coefficient 0..1>
```

The toolkit's numerics for buoyant solvers use `localLimited UBlendingFactor 1` together with `faceQualityMarker`.

## localEulerDyM

**Library:** `liblocalEulerDyM.so` · **Type:** ddt scheme · **Versions:** ESI v1806 and newer

The `localEuler` scheme (local time stepping) with mesh-motion support, so that steady-state pseudo-transient runs can be performed on moving meshes.

## reconCentral

**Library:** `libreconCentral.so` · **Type:** interpolation scheme (scalar, vector) · **Versions:** OpenFOAM 2.1.x to 2.3.x

A reconstructed central scheme after Jasak: the face value is the average of the gradient extrapolations from both sides of the face.
