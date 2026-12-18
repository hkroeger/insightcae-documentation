# OpenFOAM

InsightCAE bundles a number of extensions to OpenFOAM: boundary conditions, function objects, fvOptions, turbulence models, discretization schemes, solvers and command line utilities. Cases created by the toolkit use them automatically. They can also be used in hand-made cases.

The extensions are built separately for each OpenFOAM installation found at build time. Some of them exist only for certain OpenFOAM versions; this is noted in their sections. Version names follow the forks: "ESI" stands for OpenFOAM-ESI (openfoam.com), "OpenFOAM 2.x" for the old versions of the OpenFOAM Foundation, "foam-extend" for foam-extend.

To use a boundary condition, function object, fvOption, scheme or turbulence model in a case, load its library in `system/controlDict`:

```cpp
libs ( "libextendedFixedValueBC.so" "libzoneBalance.so" );
```

The library names are given in the sections below. The command line utilities are available as soon as the InsightCAE environment and the OpenFOAM environment are loaded.
