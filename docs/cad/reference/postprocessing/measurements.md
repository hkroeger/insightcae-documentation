# Measurements and Reports

The results of the following actions are shown in the ISCAD editor and written to the console.

## Distance

```cpp
Distance( <identifier:name>, <vector:p1>, <vector:p2> );
```

Measures the distance between the points p1 and p2 and displays a dimension.

## Angle

```cpp
Angle( <identifier:name>, <vector:p1>, <vector:p2>, <vector:pCtr> );
```

Measures the angle between the points p1 and p2 as seen from the center point pCtr.

## Diameter

```cpp
Diameter( <identifier:name>, <edgeSelection> );
Diameter( <identifier:name>, center <vector:pc>, <vector:n>, <vector:p> );
Diameter( <identifier:name>, points <vector:p1>, <vector:p2>, <vector:p3> );
```

Measures the diameter of a circle, defined either by a circular edge, by a center point, the normal vector and a point on the curve, or by three points on the curve.

## MaxRadius

```cpp
MaxRadius( <identifier:name>, <vector:p0>, <vector:axis> [, accuracy <scalar:relacc>] ) << <feature>;
```

Computes the maximum distance of the feature's geometry from the axis through point p0 in direction axis. Works on any feature. Discrete features (`STL`, `OpenFOAMPatches`) are evaluated at their mesh points. BRep features are sampled at the nodes of their triangulation, their vertices and discretized edges, with a deflection of relacc times the bounding box size (default 1e-3); the result is therefore approximate within this deflection.

## PlaneDistanceRange

```cpp
PlaneDistanceRange( <identifier:name>, <vector:p0>, <vector:n> [, accuracy <scalar:relacc>] ) << <feature>;
```

Computes the minimum and maximum signed distance of the feature's geometry from the plane through p0 with normal n (positive on the side the normal points to). Works on any feature; the geometry is sampled as for `MaxRadius`.

## FaceSizeStatistics

```cpp
FaceSizeStatistics( <identifier:name> ) << <feature>;
```

Computes the number, mean, minimum, maximum and median of the face sizes of a discrete feature. The size of a face is sqrt(face area). For `OpenFOAMPatches` features (and their patch subshapes), the original mesh faces are evaluated; for other discrete features (e.g. `STL`, or a transformed `OpenFOAMPatches`), the triangles. BRep features are rejected.

```cpp
p = OpenFOAMPatches("/path/to/case", 'rotor', 'stator');
MaxRadius(rstat, O, EZ) << p.stator;
FaceSizeStatistics(frot) << p.rotor;
```

## SolidProperties

```cpp
SolidProperties( <identifier:name> ) << <feature>;
```

Computes the properties of the feature: mass (using the density assigned to the feature), surface area, center of gravity, inertia tensor with respect to global axes and origin, and bounding box.

## Hydrostatics

```cpp
Hydrostatics( <identifier:name>, <vector:psurf>, <vector:nsurf>, <vector:elong>, <vector:evert> ) << ( <feature:hull>, <feature:ship> );
Hydrostatics( <identifier:name>, <vector:psurf>, <vector:nsurf>, <vector:elong>, <vector:evert> ) << ( <feature:hull>, <scalar:mass>, <vector:CoG> );
Hydrostatics( <identifier:name>, <vector:psurf>, <vector:nsurf>, <vector:elong>, <vector:evert> ) << ( <feature:hull>, <vector:CoG> [, density <scalar:rho>] );
```

Computes the hydrostatic properties of a floating body. The water surface is defined by point psurf and normal nsurf, elong is the longitudinal and evert the vertical direction of the ship. The hull volume feature is cut at the water surface to obtain the displaced volume; the mass and center of gravity are taken from the ship feature (assembly), or, in the second form, given directly. In the third form, only the center of gravity is given and the mass is set to the displaced volume times the water density rho (floating equilibrium; default 1000, i.e. kg/m^3 for a model in meters, use e.g. `density 1e-6` for kg and mm). Results are displaced volume, center of buoyancy, center of gravity, metacentre and the principal moments of inertia of the waterplane area.

The hull can also be a triangulated surface (`STL`). The properties are then evaluated from surface integrals over the triangulation, which needs to be the closed boundary of the floating volume: separate surface pieces which intersect each other or are nested (except cavities with inverted orientation) result in an error.

## BOM

```cpp
BOM << <feature>;
```

Creates a bill of materials of the feature (assembly) and writes it to the console. The descriptions of the parts are set using `@description` in the part models or by the `BOMDescription` property (see [Feature properties](../../symbols/features.md#feature-properties)).

## CuttingStock

```cpp
CuttingStock( <scalar:cutWidth>, <scalar:length1> [, <scalar:length2>, ...] ) << <feature1> [, <feature2>, ...];
```

Solves a cutting stock problem: all linear edges of the given features (e.g. bars of a frame) are assigned to stock bars of the given lengths so that scrap is minimized, taking a saw cut width cutWidth into account. The required number of bars of each stock length is computed. Two tables are written: one row per input edge with its assigned stock item, and one block per used stock item listing the pieces cut from it and the remaining length.
