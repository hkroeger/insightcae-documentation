# Creating an Analysis

An *analysis* (`insight::Analysis`, `base/analysis.h`) is the basic container of InsightCAE. It takes a set of parameters and computes a set of results (a `ResultSet`) from them. Each analysis has a working directory (the *execution path*) for intermediate files and result data.

Analyses are not called directly by type. They are registered in factory tables under their type name, and all front ends instantiate them through these tables:

* the command line tool `analyze`,
* the workbench GUI,
* parameter studies (`base/parameterstudy.h`), which run an analysis repeatedly with modified parameters,
* the Python bindings.

## Life Cycle

Running an analysis has three steps:

1. **Parameters:** a `ParameterSet` is created, usually from the default parameters of the analysis type (`Analysis::defaultParameters()(typeName)`), then modified by the user or loaded from an input file.
2. **Supplemented input data:** from the parameters and the execution path, the SID object of the analysis is created (`Analysis::supplementedInputDatas()`). It holds the quantities that are derived from the parameters before the run (see [Computing Supplemented Input Data (SID)](sid.md#computing-supplemented-input-data-sid)). The GUI also creates this object without running the analysis, for the parameter visualization.
3. **Execution:** the analysis object is constructed from the SID (`Analysis::analyses()`) and executed by its call operator. The result is a `ResultSet`, which can be rendered as a PDF report or saved as an ISR file.

In code (simplified from `src/toolkit/base/analysisthread.cpp`):

```cpp
auto ps = Analysis::defaultParameters()(analysisName);
// ... modify *ps ...

std::shared_ptr<supplementedInputDataBase> sid =
    Analysis::supplementedInputDatas()(
        analysisName,
        ParameterSetInput(*ps),
        executionPath,
        *progress.forkNewAction(99, "Processing input data") );

auto analysis = Analysis::analyses()(analysisName, sid);

ResultSetPtr results = (*analysis)(progress);
```

The constructor of `Analysis` calls `throwIfIncomplete()` on the SID: all deferred quantities are computed, and the analysis is not created if any of them failed. An analysis therefore never runs on incomplete input data.

## Class Structure

Concrete analyses do not derive from `Analysis` directly but from `AnalysisWithParameters`. It adds a `Parameters` struct (with the `userInformation` subset) and the accessors `p()` and `spPBase()`.

An analysis class contains:

| Member | Purpose |
|---|---|
| PDL block `PARAMETERSET>>> ... <<<PARAMETERSET` | definition of the parameters. The PDL generator produces a `Parameters` struct from it. Parameters of the base class are included with `inherits Base::Parameters`. See [Defining Parameters (PDL)](pdl.md#defining-parameters-pdl). |
| `struct supplementedInputData` | the SID class. Can be a plain `typedef supplementedInputDataDerived<Parameters> supplementedInputData;`, if nothing has to be derived from the parameters. |
| `addParameterMembers_SupplementedInputData(Class::Parameters)` | defines `p()` (the typed parameters) and `sp()` (the typed SID) |
| `declareType("Name")` | the type name, which is the key in the factory tables |
| constructor taking `const std::shared_ptr<supplementedInputDataBase>&` | called by the factory. Usually just inherited: `using AnalysisWithParameters::AnalysisWithParameters;` |
| `ResultSetPtr operator()(ProgressDisplayer&)` | performs the analysis and returns the results |

The following static functions are optional. They hide the defaults of `Analysis` and are registered together with the analysis:

| Function | Default | Purpose |
|---|---|---|
| `static AnalysisDescription description()` | empty | name and short description for the GUI and the report |
| `static std::string category()` | `"Uncategorized"` | category in the analysis selection gallery, e.g. `"Generic Analyses"` |
| `static int galleryOrder()` | 500 | position in the gallery; low values are placed on top |
| `static OperatingSystemSet compatibleOperatingSystems()` | Windows and Linux | operating systems on which the analysis can be executed |
| `static std::unique_ptr<ParameterSet> getPropositionsForParameter(path, currentValues)` | none | proposed values for a parameter, offered in the parameter editor |

## Example

A minimal analysis, following `src/addons/insight-dummies/dummyanalysis.h`:

```cpp
#include "base/analysis.h"
#include "myanalysis_pdl.h"

namespace insight {

class MyAnalysis
: public AnalysisWithParameters
{
public:
#include MYANALYSIS_PDL_MyAnalysis
/*
PARAMETERSET>>>

L = double 1.0 "[m] some length"
n = int 10 "number of steps"

<<<PARAMETERSET
*/

    struct supplementedInputData
        : public supplementedInputDataDerived<Parameters>
    {
        supplementedInputData(
            ParameterSetInput ip,
            const boost::filesystem::path& workDir,
            ActionProgress& progress );

        Supplemented<double> dx_;
    };

    addParameterMembers_SupplementedInputData(MyAnalysis::Parameters);

public:
    declareType("My Analysis");

    using AnalysisWithParameters::AnalysisWithParameters;

    ResultSetPtr operator()(ProgressDisplayer& progress) override;

    static std::string category() { return "Generic Analyses"; }
    static AnalysisDescription description()
    { return { "My Analysis", "Computes something from L and n" }; }
};

}
```

```cpp
#include "myanalysis.h"
#include "base/resultelements/scalarresult.h"

namespace insight {

defineType(MyAnalysis);
Analysis::Add<MyAnalysis> addMyAnalysis;   // registration in all factory tables

MyAnalysis::supplementedInputData::supplementedInputData(
    ParameterSetInput ip,
    const boost::filesystem::path& workDir,
    ActionProgress& ap )
: supplementedInputDataDerived<Parameters>( ip.forward<Parameters>(), workDir, ap )
{
    dx_ = deferred("dx", [this]() { return p().L/double(p().n); });
}

ResultSetPtr MyAnalysis::operator()(ProgressDisplayer& progress)
{
    auto ap = progress.forkNewAction(1, "Computing");

    auto results = createResultSet();  // contains the input parameters and the description
    results->insert<ScalarResult>("dx", sp().dx_, "step size", "", "m");
    ++*ap;

    return results;
}

}
```

Notes:

* `Analysis::Add<T>` registers the factory and all static functions listed above. Its instance must be defined at namespace scope in the library which contains the analysis.
* The PDL header (`myanalysis_pdl.h`, macro `MYANALYSIS_PDL_MyAnalysis`) is generated during the build. The library target has to call `target_add_PDL(<target>)` in its `CMakeLists.txt`.
* `createResultSet()` creates a result set, which already contains the input parameters and the analysis description.
* Inside `operator()`, files are written to `executionPath()`.
* Use the `ProgressDisplayer` to report progress (`forkNewAction()`, `message()`, `++`) and solver convergence (`update()`).
* Long-running analyses should not catch `boost::thread_interrupted`, so that they can be cancelled from the GUI.
* Analyses in add-on libraries are found at runtime. `analyze --list-analyses` shows all available types.
