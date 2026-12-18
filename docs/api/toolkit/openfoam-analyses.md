# OpenFOAM-Based Analyses

Most CFD analyses in InsightCAE follow the same sequence: create a mesh, set up an OpenFOAM case, initialize and run the solver, evaluate the results. This sequence is implemented once in the class template `OpenFOAMAnalysisTemplate<Base>` (`openfoam/openfoamanalysis.h`). A concrete analysis only implements the case-specific steps.

## The Template

`OpenFOAMAnalysisTemplate<Base>` derives from `Base` and adds:

* the parameters common to all OpenFOAM analyses (inherited from `Base::Parameters`):
  * `run/OFEname`: the OpenFOAM installation to use,
  * `run/np`: number of processors,
  * `run/mapFrom`: case to map an initial solution from,
  * `run/potentialinit`, `run/evaluateonly`, `run/preprocessonly`,
  * `mesh/linkmesh`: link the mesh of another case instead of creating one,
  * `eval/reportdicts`, `eval/skipmeshquality`,
* the implementation of `operator()`, which runs the steps below,
* helpers such as `np()`, `reportIntermediateParameter()`, `installConvergenceAnalysis()`.

`Base` has to be an analysis class with `Parameters` and `supplementedInputData` types, i.e. `AnalysisWithParameters` or a class derived from it. The usual case is the typedef

```cpp
typedef OpenFOAMAnalysisTemplate<AnalysisWithParameters> OpenFOAMAnalysis;
```

Using the template with another base allows combining the OpenFOAM workflow with an existing non-CFD analysis, which contributes its own parameters and supplemented input data. Example from `src/addons/insight-fmu/buildingventilationforcedflow.h`, where `BuildingVentilation` defines the building model and `BuildingVentilationCFDMesh` adds the meshing on top:

```cpp
typedef
    BuildingVentilationCFDMesh<
        OpenFOAMAnalysisTemplate<
            BuildingVentilation<ForcedFlowVentilationZone> > >
    BuildingVentilationForcedFlowBase;
```

The SID type of the template is `supplementedInputDataDerived<Parameters, Base::supplementedInputData>`, so the SID of `Base` is retained.

OpenFOAM analyses run only on Linux (`compatibleOperatingSystems()` returns `LinuxOS`).

## Execution Sequence

`operator()` calls the following virtual functions in this order. Functions marked *pure* have to be implemented by the derived class; all others have default implementations which can be overridden. Overrides usually call the base implementation.

| Step | Function | Default behaviour |
|---|---|---|
| 1 | `prepareCaseCreation(progress)` | nothing. Hook for actions before the case setup, e.g. running a preliminary solver to obtain settings. |
| 2 | `createCaseOnDisk(runCase, progress)` | runs steps 2a–2g |
| 2a | `calcDerivedInputData(progress)` | nothing. Typically reports derived quantities by `reportIntermediateParameter()`. They appear in the section "Derived Input Data" of the report. |
| 2b | `createMesh(meshCase, progress)` | *pure*. Creates the mesh in `executionPath()`. Skipped if a mesh is already present or `mesh/linkmesh` is set. |
| 2c | `createCase(runCase, progress)` | *pure*. Inserts the case elements (numerics, transport properties, boundary conditions, turbulence model, function objects) into `runCase`. |
| 2d | `createDictsInMemory(runCase, dicts)` | creates the OpenFOAM dictionaries from the case elements |
| 2e | `applyCustomOptions(runCase, dicts)` | checks the number of subdomains in `decomposeParDict` against `np()`. Hook for modifying dictionaries before they are written. |
| 2f | `writeDictsToDisk(runCase, dicts)` | writes the case to disk. Skipped, if output time directories are already present. |
| 2g | `applyCustomPreprocessing(runCase, progress)` | nothing. Hook for modifications of the case on disk, e.g. running `setFields`. |
| 3 | `initializeSolverRun(progress, runCase)` | maps the solution from `run/mapFrom`, runs `decomposePar` for parallel runs, optionally `potentialFoam`. Skipped if `run/evaluateonly`. |
| 4 | `runSolver(progress, runCase)` | runs the application from `system/controlDict` until `endTime`. Solver output is analysed for progress and convergence. Skipped if `run/evaluateonly` or `run/preprocessonly`. |
| 5 | `finalizeSolverRun(runCase, progress)` | runs `reconstructPar` for the latest time step if needed |
| 6 | `evaluateResults(runCase, progress)` | creates the result set: input parameters, mesh quality report, optionally the dictionaries, derived input data. Derived classes add their own evaluation. |

Because existing meshes, case files and output times are detected and not overwritten, an interrupted analysis can be restarted in the same execution directory, and `run/evaluateonly` re-evaluates an existing case.

## Deriving an OpenFOAM Analysis

The structure is the same as for any analysis (see [Creating an Analysis](analyses.md#creating-an-analysis)). The differences:

* derive from `OpenFOAMAnalysis` (or from `OpenFOAMAnalysisTemplate<YourBase>`),
* include the template parameters in the PDL with `inherits OpenFOAMAnalysis::Parameters`. Sets with the same name (e.g. `mesh`, `run`, `eval`) are merged with the inherited ones,
* do not implement `operator()`; implement `createMesh()` and `createCase()` instead, and override `evaluateResults()` and the other hooks as needed.

Example, condensed from `src/modules/generic/numericalwindtunnel.h`:

```cpp
#include "openfoam/openfoamanalysis.h"
#include "numericalwindtunnel_pdl.h"

namespace insight {

class NumericalWindtunnel
: public OpenFOAMAnalysis
{
public:
#include NUMERICALWINDTUNNEL_PDL_NumericalWindtunnel
/*
PARAMETERSET>>>
inherits OpenFOAMAnalysis::Parameters

geometry = set { ... } "Geometry"
mesh = set { ... } "Properties of the computational mesh"
fluid = set {
  turbulenceModel = dynamicclassparameters "insight::turbulenceModel" default "kOmegaSST" "Turbulence model"
} "Parameters of the fluid"
eval = set { ... } "Parameters for evaluation after solver run"

<<<PARAMETERSET
*/

  struct supplementedInputData
      : public supplementedInputDataDerived<Parameters>
  {
    supplementedInputData(
          ParameterSetInput ip,
          const boost::filesystem::path& workDir,
          ActionProgress& progress );

    Supplemented<double> Lref_;
    // ... domain dimensions, geometry, blocking
  };

  addParameterMembers_SupplementedInputData(NumericalWindtunnel::Parameters);

public:
  declareType("Numerical Wind Tunnel");

  NumericalWindtunnel(const std::shared_ptr<supplementedInputDataBase>& sp)
  : OpenFOAMAnalysis(sp) {}

  void calcDerivedInputData(ProgressDisplayer& progress) override;
  void createMesh(OpenFOAMCase& cm, ProgressDisplayer& progress) override;
  void createCase(OpenFOAMCase& cm, ProgressDisplayer& progress) override;
  ResultSetPtr evaluateResults(OpenFOAMCase& cm, ProgressDisplayer& progress) override;

  static std::string category() { return "Generic Analyses"; }
  static AnalysisDescription description() { return {"Numerical Wind Tunnel", ""}; }
};

}
```

The implementation (condensed from `numericalwindtunnel.cpp` and `numericalwindtunnel_eval.cpp`):

```cpp
defineType(NumericalWindtunnel);
Analysis::Add<NumericalWindtunnel> addNumericalWindtunnel;

void NumericalWindtunnel::calcDerivedInputData(ProgressDisplayer&)
{
  reportIntermediateParameter("Lref", sp().Lref_,
      "reference length of object (bounding box diagonal)", "m");
}

void NumericalWindtunnel::createMesh(OpenFOAMCase& cm, ProgressDisplayer& progress)
{
  // e.g. blockMesh followed by snappyHexMesh, written into executionPath()
}

void NumericalWindtunnel::createCase(OpenFOAMCase& cm, ProgressDisplayer&)
{
  path dir = executionPath();

  OFDictData::dict boundaryDict;
  cm.parseBoundaryDict(dir, boundaryDict);   // patches of the mesh created before

  cm.insert(new steadyIncompressibleNumerics(cm, steadyIncompressibleNumerics::Parameters()
      .set_endTime(1000.0) ));
  cm.insert(new singlePhaseTransportProperties(cm, singlePhaseTransportProperties::Parameters()
      .set_nu(p().fluid.nu) ));
  cm.insert(new forces(cm, forces::Parameters()
      .set_rhoInf(p().fluid.rho)
      .set_patches(patchList)
      .set_name("forces") ));

  cm.insert(new PressureOutletBC(cm, "side1", boundaryDict));
  // ... further boundary conditions
  cm.addRemainingBCs<WallBC>(boundaryDict, WallBC::Parameters());

  insertTurbulenceModel(cm, p().fluid.turbulenceModel);
}

ResultSetPtr NumericalWindtunnel::evaluateResults(OpenFOAMCase& cm, ProgressDisplayer& pp)
{
  // mesh quality, derived input data etc. from the template
  auto results = OpenFOAMAnalysis::evaluateResults(cm, pp);

  double Re = p().operation.v*sp().Lref_/p().fluid.nu;
  results->insert<ScalarResult>("Re", Re, "Reynolds number", "", "");
  // ... force coefficients, plots, renderings

  return results;
}
```

Guidelines:

* Compute geometry-dependent quantities (domain size, cell counts, CAD features) in the SID, not in `createMesh()` or `createCase()`. Then they are computed in parallel, checked before the run starts, and available to the parameter visualization in the GUI.
* `createMesh()` gets its own `OpenFOAMCase` object. Case elements needed only for meshing (e.g. `meshingNumerics`) are inserted there, not into the run case.
* In `createCase()`, read the patches of the existing mesh with `parseBoundaryDict()`, insert the boundary conditions of the known patches and finish with `addRemainingBCs<...>()`, so that every patch has a boundary condition.
* Use the number of processors from `np()`, not from `p().run.np` directly: `np()` resolves values < 1 to the number of available processors.
* To stop the solver run on convergence, register `ConvergenceAnalysisDisplayer` objects with `installConvergenceAnalysis()` (e.g. in `createCase()`). The solver is stopped, once all of them report convergence.
* Override `evaluateResults()` by calling the template implementation first and adding to the returned result set.
