# Automation of Simulation Workflows

InsightCAE is built on top of available open-source engineering analysis tools. Closed-source tools could be used as well. By far the most used tool is the CFD software OpenFOAM.

Some tasks need custom extensions to these tools. InsightCAE contains a selection of such extensions, which are included in the distribution packages (see [Extensions to Backend Tools](../extensions_to_tools/insightcae-extensions.md)).

The core of the project is the **toolkit library**. It implements the central classes of the workflow management: parameter set storage and tools, and result set storage and tools. The toolkit library also keeps the list of available analysis modules, which can be extended at run time by add-ons.

On top of the toolkit library, custom analysis modules can be created. The base distribution contains a number of generic analysis modules, such as the [Numerical Wind Tunnel](#numerical-wind-tunnel), and generic test case analyses like the flat plate, channel flow and pipe flow. These can serve as examples for your own implementations.

The figure below shows how the parts of the project relate to each other. Each layer on the left builds on the layers below it:

- the **front ends** (workbench, `analyze`, `isResultTool`, the `isof*` tools and the `iscad` editor) are the programs the user works with,
- they run **analyses**: built-in modules, add-on libraries or Python scripts,
- the analyses are implemented with the **libraries**: the toolkit, the CAD library and the Python bindings. Their parameter sets are written in the Parameter Definition Language (PDL), which generates the corresponding C++ code,
- the libraries drive the **backend tools**, some of which InsightCAE adds to with its own **extensions**.

The panel on the right shows the data flow of a single run: a parameter set goes in, and a result set and a report come out.

![Structure of the InsightCAE project](insightcae-architecture.svg){ width="100%" }

## Terms and Definitions

### Analysis (Simulation App)

An **analysis**, also called a **workflow module** or **simulation app**, is an automated simulation procedure. It works like a function in a programming language: it takes input parameters, performs some actions (e.g. a numerical simulation, including all pre- and post-processing steps) and returns a structured result.

InsightCAE keeps a list of available analyses that can be extended at run time, either by shared libraries containing more analysis modules or by Python scripts. See [Writing Analyses](writing-analyses.md).

### Parameter Set

A **parameter set** is the complete input of an analysis. It is a hierarchical collection of parameters. Parameter sets are stored as human-readable XML files with the extension `*.ist`. They can be edited in the [workbench](workbench.md) or in any text editor.

The parameter types are listed below. The type names are the keywords used in the Parameter Definition Language (PDL), in which the parameter sets of analyses are defined.

**Values**

| Type | Description |
|---|---|
| `double` | a floating point value |
| `dimensionedScalar` | a floating point value with a physical unit, e.g. a length, pressure or volume flux. It can be entered in any compatible unit (e.g. mm or m), and the preferred unit is stored with the value |
| `int` | an integer value |
| `bool` | a boolean value (yes/no) |
| `string` | a simple text |
| `vector` | a 3-tuple of doubles. It can be marked as a `point` or a `direction`; such vectors can then be picked in the 3D view of the workbench |
| `matrix` | a matrix with an arbitrary number of rows and columns |
| `doubleRange` | a set of double values, e.g. the operating points of a parameter study |
| `date`, `datetime` | a calendar date, or a date with time of day |
| `spatialTransformation` | a translation, a rotation and a scale factor, applied in this order |

**Selections**

| Type | Description |
|---|---|
| `selection` | one item from a fixed list of options |
| `librarySelection` | one entry from a library of predefined properties (e.g. materials or wall constructions) |
| `labeledArrayKeySelection` | one of the labels of a `labeledarray` elsewhere in the parameter set |

**Files and geometry**

| Type | Description |
|---|---|
| `path` | a file. It is stored relative to the parameter file, or can be embedded into it |
| `directory` | a directory |
| `openfoamCaseDirectory` | an existing OpenFOAM case directory, e.g. a case to map an initial solution from |
| `cadgeometry` | a geometry: an STL, STEP, IGES or BREP file, or an ISCAD model |
| `cadsketch` | a 2D sketch with dimensions and constraints, edited in a sketch editor opened from the parameter editor |

**Compounds**

These contain other parameters and build up the hierarchy of the parameter set:

| Type | Description |
|---|---|
| `set` (subset) | a group of parameters, like a subdirectory |
| `selectablesubset` | a group of parameters whose content depends on which of several options is selected. Each option has its own set of parameters |
| `dynamicclassconfig`, `dynamicclassparameters` | a `selectablesubset` whose options are the implementations registered at run time for some model, e.g. the available turbulence models, each with its own parameters |
| `includedset` | the parameter set of another component, included as a group |
| `array` | a list of parameters of the same type, addressed by index |
| `labeledarray` | a list of parameters of the same type, addressed by a label instead of an index (e.g. the named objects in a wind tunnel) |

Many analyses need external files, such as CAD data in STL or another format. A parameter set refers to them by a path relative to the `*.ist` file. Alternatively, the files can be embedded into the XML file in base64-encoded form. This makes it easy to move a setup to another computer, e.g. for remote execution. See [Saving Parameters](workbench.md#saving-parameters).

#### Parameter Paths

Throughout this manual and on the command line, individual parameters are addressed with a file-path-like notation, in which subsections are separated by slashes. For example, `run/evaluateonly` is the parameter `evaluateonly` in the subsection `run`.

For array elements, the index of the element is inserted after the array name. For example, `mesh/refinementZones/0/lx` is the parameter `lx` in the first element of the array `refinementZones` in the subsection `mesh`. For a `labeledarray`, the label is used instead of the index, e.g. `geometry/objects/body`.

### Result Set

The output of an analysis is a **result set**. This is a hierarchical data structure with elements such as scalar values, charts, contour plots, images and tables. It can be saved as an XML file (`*.isr`) and rendered into a PDF report. See [Working with Result Sets](result-sets.md).

### Case Element

OpenFOAM cases are assembled from **case elements**. Each case element represents one functional feature, such as a boundary condition or a turbulence model. A case element is not tied to a single configuration file; it can modify several files of a case. Cases can be composed interactively from the available case elements in the [OpenFOAM Case Builder](openfoam-tools.md#case-setup-gui-isofcasebuilder).

## Available Simulation Workflows

The generic analyses below come with the base distribution. They are listed under the category *Generic Analyses* in the workbench. Use `analyze --list-analyses` to see every analysis installed on your system, and `analyze --list-features <analysis>` to see its switchable options (see [Console Execution](analyze.md)).

### Numerical Wind Tunnel

Computes the flow around one or more objects in a box-shaped virtual wind tunnel with OpenFOAM. Main input:

- `geometry/objects`: the object geometries (STL, STEP or IGES), plus the `transformation` (forward and upward direction, origin), the `attitude` (roll, trim, yaw) and the `verticalPlacement` (on the floor, on the ceiling, centred or at a given height),
- `geometryscale`: the factor to scale the geometry files to metres,
- `mesh`: resolution relative to the object diagonal, surface refinement levels, prism layers, optional refinement boxes and an optional longitudinal symmetry plane,
- `operation`: incident velocity, homogeneous or cyclic inflow, and the types of the floor, ceiling and side boundaries (fixed or moving walls, symmetry planes, outlets),
- `fluid`: density, viscosity and turbulence model.

The result set contains, for each object and for all objects together, the total resistance, lateral force, lift force and yaw moment, the corresponding coefficients and the effective power, plus charts of their convergence history.

### Internal Pressure Loss

Computes the pressure loss of an internal flow, e.g. through a duct or a valve. The flow channel is assembled from pieces of geometry in `geometry`. Each piece is given a role: wall, inlet (velocity, mass flow, volume flow or pressure), outlet, symmetry, porous volume, or refinement only. Steady or unsteady simulation and, optionally, heat transfer with buoyancy can be selected under `operation`.

The result set contains the area-averaged total pressure on each boundary, the pressure difference between each inlet and outlet, the mass flows, streamlines, the pressure on the walls and, optionally, velocity and pressure in additional cut planes.

The related analysis *Internal Pressure Loss Characteristic Map* repeats this calculation for several volume fluxes and reports a chart of pressure loss against volume flux.

## Contents of This Chapter

- [Writing Analyses](writing-analyses.md): how analyses are implemented in Python or C++
- [The Workbench GUI](workbench.md): editing parameters, running analyses and viewing results
- [Remote Execution](remote-execution.md): running analyses on SSH or WSL hosts
- [Console Execution: analyze](analyze.md): running analyses in batch mode
- [Working with Result Sets](result-sets.md): viewing, rendering, filtering and comparing results
- [OpenFOAM-based Simulation Apps](openfoam-apps.md): restarts, cleaning, evaluation only, inspecting running cases
- [OpenFOAM Support Tools](openfoam-tools.md): `isofCaseBuilder`, `isofExecutionManager`, `isofPlotTabular`, `isofCleanCase`, `isofManageFunctionObject`, `isofParseSolverLog`, `isofRenamePatches`, `isofVTKToField` and helper scripts
- [Extracting Feature Edges with Blender](feature-edges-blender.md)
