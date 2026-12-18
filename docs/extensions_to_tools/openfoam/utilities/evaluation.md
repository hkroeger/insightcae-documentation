# Evaluation

## binningProfile

Divides the domain along an axis into bins and writes the area-weighted bin averages of fields on wall patches, selected patches and/or in the cell interior, to `postProcessing/binningProfile/<time>/`.

```bash
binningProfile '(1 0 0)' '(wallShearStress p)' [-p0 '(0 0 0)'] [-n 100] [-walls] [-patches '(hull.*)'] [-interior]
```

At least one of `-walls`, `-patches` or `-interior` must be given. Used by the toolkit, e.g. for wall shear stress profiles in the channel and flat plate test cases.

## computeVectorPotential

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

### Usage

```cpp
computeVectorPotential [-UName U] [-UMeanName UMean] [-AName A] [-writeResidual] [time selection options] [-parallel]
```

Example: vector potential of the velocity fluctuation at the latest time:

```cpp
computeVectorPotential -latestTime -UMeanName UMean
```

The case does not need any entries for `A` in `fvSchemes` or `fvSolution`. If `fvSolution` contains a solver entry `A`, it is used for all linear solves. Otherwise PCG/DIC with a tolerance of 1e-10 is used.

### Options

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

### Boundary conditions

If the field `A` does not exist, the boundary conditions are created as follows:

* Constraint patches (`cyclic`, `cyclicAMI`, `processor`, `empty`, `wedge`, ...) get their constraint type.
* All other patches get a `directionMixed` condition with zero tangential value (`n x A = 0`) and zero normal gradient (`div(A) = 0` at the boundary). This is exact for impermeable boundaries like walls.
* Symmetry planes (`symmetryPlane`, `symmetry`) get the same `directionMixed` condition. The `symmetryPlane` condition would be wrong, because `A` is an axial vector: its tangential components are antisymmetric across a mirror plane.

On boundaries with in- or outflow (`U.n != 0`), the default conditions are not exact. The tangential value of `A` on these boundaries is determined by the velocity distribution and must be prescribed by the user. To do so, create a field `A` with suitable boundary conditions in the time directory (e.g. `fixedValue` with the correct tangential values). Its boundary conditions are then used.

Note: an `A` field written by a previous run of the tool also contains the boundary values of the harmonic correction. It is reused, if it is not deleted.

### Periodic boundaries and harmonic correction

The solution of the Poisson equation with zero tangential wall values cannot represent a net flux through a pair of periodic patches. Examples are the bulk flow in a periodic channel or pipe and the swirl through the periodic sides of a rotational sector. This part of the velocity field is a potential flow (curl-free and divergence-free). It is restored by a least-squares fit of the remaining residual `U - curl(A)` with the curls of two kinds of correction fields:

* linear fields `M (x - x0)`, which are constructed such that they are periodic themselves. This means `M t = 0` for each translational periodic pair with separation `t`, and `M R = R M` for each rotational pair with rotation `R` about the centre `x0`. Wedge front/back patches and empty directions of 2D meshes are treated in the same way.
* harmonic fields (solutions of `laplacian(H) = 0`) with a tangential value of one coordinate direction on a single patch and zero on all others. They represent different constant values of the stream function on separate walls.

All correction fields satisfy the periodic constraints, so `A` remains periodic. The transformation of translational and rotational `cyclic` and `cyclicAMI` patches is determined from the patch geometry. This also works for decomposed cases, where the cyclic faces are distributed to `processorCyclic` patches.

A mean velocity along a direction which is periodic in all directions (e.g. a triply periodic box with a mean flow) cannot be represented by any periodic vector potential. In this case, the missing mean velocity is reported in a warning. If required, subtract it first using `-UMeanName`.

The correction fields are only constructed per patch. If separate walls are contained in a single patch (e.g. inner and outer cylinder of an annulus), the walls should be split into separate patches.

### Defect correction

The compact laplacian and the Gauss curl (with linear interpolation) do not match exactly. For fields with a lot of content at grid scale (e.g. turbulent fluctuations from LES), this mismatch causes a significant error. It is removed by a defect correction. Each iteration computes the residual `r = U - curl(A)`, solves `laplacian(dA) = -curl(r)` with homogeneous boundary conditions and adds `dA` to `A`. The iteration is accelerated by Anderson mixing. For smooth fields, it converges within a few iterations. For LES fluctuation fields, the default of 30 iterations considerably reduces the residual. Each iteration costs one Poisson solution, so `-maxDefectIter` can be lowered if run time matters more.

### Outer iterations

Each Poisson equation is solved component-wise (segregated). Some couplings between the components are treated explicitly: across rotational periodic patches, in the `directionMixed` conditions on inclined walls, and in the non-orthogonal correction. These are converged by outer iterations, accelerated by Anderson mixing, until the relative change falls below `-outerTol`. On 2D meshes, the component normal to the plane (the stream function) is solved as a separate scalar equation, since OpenFOAM does not solve the empty direction of vector equations.

### Diagnostics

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

## minPatchPressure

(Source in `functionObjects/minPatchPressure`.) Reports, for each time, the pressure below which a given fraction of the patch area lies, i.e. a minimum pressure that ignores single outlier faces.

```bash
minPatchPressure <patch> <areaFraction>
```

Used by the toolkit for pressure evaluations on patches.

## momentumBalance

Computes the momentum flux plus the pressure force through the boundary of a cell set, F = Σ(ρ·φ·U + p·Sf), and writes the boundary faces with their contributions to `<time>/<cellSet>_visualization.vtk`. The density field is used if it exists, otherwise the given density.

```bash
momentumBalance <cellSet> <rho>
```

## movingProbes

Samples the pressure at probe points that move with a constant velocity (x = x0 + U·t) and writes one row per time step to a text file.

```bash
movingProbes '((0 0 0) (1 0 0))' '(5 0 0)' <outputFile>
```

## patchArea

Prints the area, average normal and centroid of all patches matching a regular expression, and the totals.

```bash
patchArea 'hull.*'
```

Used by the toolkit and the internal pressure loss analysis.

## projectedArea

Prints the area of the selected patches projected onto a plane normal to a direction, e.g. the frontal area for drag coefficients.

```bash
projectedArea '(hull.*)' '(1 0 0)'
```

Used by the numerical wind tunnel analysis for the reference area.

## viscousForceProfile

Divides the walls along a direction into bins and writes the profile of the axial component of `viscousForce` and `viscousForceMean` to `postProcessing/viscousForceProfile/<time>/`.

```bash
viscousForceProfile '(1 0 0)' [-n 100]
```

## volumeLosses

Computes the loss of total energy flux in volumes defined by closed STL surfaces: the integral of ρ·(½|U|² + p)·φ over the bounding faces. The per-face data is written to `<id>.csv`.

```bash
volumeLosses '((valve (valve.stl (0 0 1))))' <rho>   # (id (stlFile (outsidePoint)))
```

## wallShearStressInter

Computes and writes the wall shear stress for incompressible or (with `-twoPhase <alphaField>`) two-phase VOF cases.

```bash
wallShearStressInter [-twoPhase alpha.water]
```

## yPlusInter

Computes and writes `y+` on wall-function patches for two-phase VOF cases, together with the wall distance `y`.

```bash
yPlusInter
```

## zoneExtrema

Prints the component-wise minimum and maximum of a vector field in a cell zone.

```bash
zoneExtrema U <cellZone>
```

Used by the toolkit for evaluations in zones.
