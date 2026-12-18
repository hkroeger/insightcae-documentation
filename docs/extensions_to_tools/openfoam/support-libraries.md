# Support Libraries

## additionalThermos

**Library:** `libadditionalThermos.so` (source in `tools/additionalThermos`) · **Versions:** ESI v2112, v2506, v2606

Adds a thermophysical model combination that OpenFOAM doesn't provide by default: `heRhoThermo` with `pureMixture`, `WLFTransport` (viscosity after Williams-Landel-Ferry, for polymer melts), `hConstThermo`, `icoPolynomial` and `sensibleEnthalpy`. The toolkit loads it in its case element for compressible single-phase thermophysical properties.

## blockMeshProjectedSplineEdge

**Library:** `libblockMeshProjectedSplineEdge.so` (source in `tools/blockMeshProjectedSplineEdge`) · **Versions:** ESI v2112, v2506, v2606

Adds the edge type `projectSpline` to `blockMesh`: a spline through the given points, whose interior points are projected onto surfaces from the `geometry` section.

```cpp
edges
(
    projectSpline 0 1 ((0.5 0.1 0) (1.0 0.15 0)) (bladeSurface)
);
```

Load the library with `libs` in `blockMeshDict`. Used by the toolkit's block mesh templates, e.g. for propeller meshes.

## consistentCurveSampleSet

**Library:** `libconsistentCurveSampleSet.so`

A sample set type `consistentCurve` for the `sets` section of sampling dictionaries, defined by a list of `points`. The toolkit uses it for line sampling.

## FieldDataProvider

**Library:** `libfieldDataProvider.so`

The FieldDataProvider is a swiss-army-knife-like source for field data. It is used wherever field data is required as a parameter, e.g. in the [extendedFixedValue](boundary-conditions.md#extendedfixedvalue) boundary condition and the [setProfile](utilities/initialization.md#setprofile) utility.

The field data is described by a single line of text. The provided data can be steady or unsteady and homogeneous or inhomogeneous.

The syntax of the input line is:

```cpp
<provider type> [additional input for some provider types] <steady|unsteady>   <time instance 1 data>  <time instance 2 data> ...
```

The keywords `unsteady` or `steady` select whether the input is time dependent. The `steady` keyword is the default and can be omitted. For unsteady input, the time instance data is a pair of a scalar time value and the value data. In the steady case, only the value data is required.

The provider types are described below.

### uniform

The value data is a single value.

```cpp
uniform (1 0 0)
```

### nonuniform

The value data is a list of values. The required number of entries depends on the context in which the FieldDataProvider is used. For a boundary condition, for example, it needs to match the number of faces.

```cpp
nonuniform 7(0 0 0 1 1 2 3)
```

### linearProfile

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

### radialProfile

Like `linearProfile`, but the coordinate is the radial distance from an axis. The additional input is the base point and the direction of the axis; the value data is the name of a table file with components vs. radius.

```cpp
radialProfile (0 0 0) (0 0 1) "$FOAM_CASE/U_vs_r.txt"
```

### circumferentialProfile

The input for each instant is a file containing a table of components vs. angle. The coordinate system specification requires the base point, the axis direction and the direction of angle 0. For each face, the angle is computed, the values for that angle are interpolated from the table and applied to the boundary. Tensor values are transformed according to the angle.

```cpp
circumferentialProfile (0 0 0) (0 0 1) (1 0 0) steady "$FOAM_CASE/T_vs_phi.txt"
```

In this example, the coordinate system has its origin at (0 0 0), the axis points along the global Z direction and the angle 0 is along the global X direction. The profile points are read from the file `T_vs_phi.txt` in the case directory.

### fittedProfile

Each component is given as a polynomial of the coordinate along an axis. The additional input is the origin and the direction of the axis; the value data is one list of polynomial coefficients per component, highest order first.

```cpp
fittedProfile (0 0 0) (0 1 0) (-1 0 1) (0) (0)   // Ux = 1 - y², Uy = Uz = 0
```

### fitted2DProfile

Each component is the product of two polynomials in two coordinates t and u along two directions. The additional input is the origin and the two directions. For each component, two coefficient lists follow, for t and for u, each optionally preceded by a minimum and maximum, to which the coordinate is clipped before the polynomial is evaluated.

```cpp
fitted2DProfile (0 0 0) (0 1 0) (0 0 1)
   0 0.5 (-4 4 0)  (1)   // Ux = 4y - 4y² with y clipped to [0, 0.5], uniform in z
   (0) (0)               // Uy = 0
   (0) (0)               // Uz = 0
```

### vtkField

The data is read from a VTK file and interpolated to the CFD grid. The VTK grid needs to coincide geometrically with the target CFD mesh. There may be many fields in the VTK dataset; the one to be used has to be specified. For symmetric tensors, `componentOrder VTK` selects the VTK component order instead of the OpenFOAM order (default `componentOrder OpenFOAM`).

```cpp
vtkField "$FOAM_CASE/data.vtk" "U"
```

## forceSources

**Library:** `libforceSources.so`

A registry of named forces in a running simulation. Every [extendedForces](function-objects.md#extendedforces) function object registers its result here under its name. Where a force is needed as input, e.g. for the thrust of [extendedRigidBodyMotion](fvoptions.md#extendedrigidbodymotion), it is given as an expression:

| Expression | Meaning |
|---|---|
| `constant (fx fy fz)` | a constant force |
| `lookup <name>` | the force registered under this name |
| `... minus <expression>` | subtract another force |
| `... multiplied <factor>` | multiply by a factor |
| `... relaxed <factor> (fx fy fz)` | under-relax over time, starting from the given vector |

For example, `lookup propellerForces multiplied -1 relaxed 0.3 (0 0 0)`.

## globalCoordinateSystems

**Library:** `libglobalCoordinateSystems.so`

A registry of named coordinate systems in a running simulation, including the predefined `global` system. The bodies of [extendedRigidBodyMotion](fvoptions.md#extendedrigidbodymotion) register their body-fixed systems here, so that thrust forces and MRF zones can be attached to a moving body by `coordinateSystemName`.

## Libraries for Extension Developers

These libraries contain no user-selectable models; they are used to write the other extensions:

- `uniof`: header macros that hide the API differences between the supported OpenFOAM versions, plus the library `uniof_tools` with common helpers (e.g. boundary face search and a common base class for function objects),
- `globalRegistry`: header-only base classes for the registries of `forceSources` and `globalCoordinateSystems`.
