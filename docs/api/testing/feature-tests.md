# Analysis Feature Tests

Analyses have many optional features: switches, selections and arrays in their PDL parameters. These features can interfere with each other, and it is impossible to test all combinations. A *feature manifest* lists, per analysis, the features to vary, the values to test, and the combinations that are invalid or need closer coverage. From it:

* the **gate test** `analysis_feature_manifests` checks that every analysis is covered and that no new switch is left unclassified (no OpenFOAM needed, takes seconds);
* `isAnalysisFeatureManifest configs` generates a **pairwise covering array** (every feasible pair of feature values appears in at least one configuration), stored in `<Name>.configs` next to the manifest;
* each configuration becomes a **ctest** (once per OpenFOAM version for OpenFOAM analyses). It runs the analysis with `run/preprocessonly` (mesh and case setup, no solver run), then runs the solver for a single time step on the real mesh (decomposed cases in parallel; with the time step control of the case, i.e. `adjustTimeStep`/`maxCo` as configured, stopped after the first step by `stopAt nextWrite`; the controlDict is restored and the written time directory is removed afterwards, the output is in `log.singlestep`), and fails on messages about ignored configuration (unknown function objects, libraries that could not be loaded, ...). `isAnalysisFeatureManifest run ... --dry-run` uses the ESI `<solver> -dry-run` instead, which is faster, but replaces the mesh by a 1D column mesh: cell sets, AMI patches, force function objects and similar elements of the real case fail on it.

Two opt-in kinds of full runs come from the same `.configs` file:

* **smoke tests** (`-DINSIGHT_TEST_ANALYSIS_SMOKE=ON`, label `analysis-smoke`): solver, evaluation and report on the coarse base case. The `smoke` overrides of the manifest shorten the run; OpenFOAM analyses inherit `run/limitTimeSteps=20` from the `OpenFOAMAnalysis` manifest. The configurations are:
    * `smk01` "default": the base parameter set;
    * `smk02` "all on": all bools true, all arrays at their largest listed size (values that are part of an `exclude` rule are changed back);
    * one full run per `regression` rule;
    * fragments (see below): one full run per value the fragment adds.

    `evlNN` configurations vary the `scope=eval` features pairwise. They copy the case of `smk01` (ctest fixture) and run the analysis with `run/evaluateonly`, so the solver doesn't run again. Analyses without `run/evaluateonly` are run completely.
* **reference tests** (`-DINSIGHT_TEST_ANALYSIS_REFERENCE=ON`, label `analysis-reference`): validated configurations (`reference`) with their own parameter set. They run completely and compare scalar results with the `expect` lines and the elements of stored reference result sets (`expect ... results=<file>.isr`: scalars, vectors, tables and chart curves within tolerances, see [Reference Result Sets](feature-manifest-reference.md#reference-result-sets)). A table of expected and actual values is printed.

Each full run saves `results.isr` in its work directory and, if `pdflatex` is available, generates `report.pdf` (`INSIGHT_TEST_SKIP_REPORT=1` skips it). A full run fails if the analysis throws, returns an empty result set, or the report generation fails. The timeouts are set by the CMake variables `INSIGHT_TEST_ANALYSIS_SMOKE_TIMEOUT` and `INSIGHT_TEST_ANALYSIS_REFERENCE_TIMEOUT`.

Parameter studies (`OpenFOAMParameterStudy`, e.g. "Airfoil 2D Polar") get their own manifest with a base parameter set that contains a small range (two values). The setup tests set up all subcases with `run/preprocessonly`; there is no single case in the work directory, so the single-step solver check is skipped, and the combined evaluation of the study is skipped as well. The smoke runs execute the complete study including the combined evaluation. The features of the single case are covered by the manifest of the base analysis, so the study manifest only needs representatives.

The sources of the tool and of the test generation are in `test/analyses/`.

## Manifest Directories

The manifests are not collected in one place. Each module keeps the manifests of its own analyses in a *manifest directory*, usually `test/features` below the module source directory, and registers it in its `CMakeLists.txt`:

```cmake
insight_register_analysis_manifests(<module> test/features [REQUIRES_MODULES <m>...])
```

`<module>` is the name of the module library as it appears in the `library` line of the manifests (the label of its `.module` file, e.g. `genericmodules`). The directories registered in the InsightCAE sources are currently:

| Module | Manifest directory | Contents |
|---|---|---|
| `toolkit` | `src/toolkit/openfoam/test/features` | abstract manifest `OpenFOAMAnalysis`, inherited by all OpenFOAM analyses |
| `genericmodules` | `src/modules/generic/test/features` | "Numerical Wind Tunnel", "Internal Pressure Loss"; abstract manifest `NumericalWindTunnelBase` (all features of "Numerical Wind Tunnel", also inherited by "Simplified Ship Analysis") |
| `testcases` | `src/modules/testcases/test/features` | all analyses of the module: "Airfoil 2D", "Airfoil 2D Polar", "Channel Flow Test Case (Axial Cyclic)", "Flat Plate Boundary Layer Test Case", "Parallel Efficiency", "Parallel Efficiency vs. Cell Count", "Pipe Flow Test Case (Axial Cyclic)" |
| `brake` | `src/addons/insight-brake/test/features` | add-on insight-brake: "Brake Disk Temperature Analysis" |
| `gas_dispersion` | `src/addons/insight-gas_dispersion/test/features` | add-on insight-gas_dispersion: "Gas Dispersion" |
| `electricmotor` | `src/addons/insight-electricmotor/test/features` | add-on insight-electricmotor: "Brushless PM Motor" (12 slot / 10 pole test motor from `makegeometry.py`); reference tests with three published motors (`refcase_*`, reference result sets from `makereferences.py`) |
| `electronicscooling` | `src/addons/insight-electronicscooling/test/features` | add-on insight-electronicscooling: "Electronics Cooling" (housing with vents, main board with four components, vertical daughter board; geometry from `geometry/electronicscooling_testgeometry.iscad`) |
| `simpleship` | `src/addons/insight-simpleship/test/features` | add-on insight-simpleship: "Simplified Ship Analysis" (inherits `NumericalWindTunnelBase`), "Simplified Ship Yaw Characteristic Map" |
| `propeller` | `src/addons/insight-propeller/test/features` | add-on insight-propeller: all analyses. Abstract manifest `PropellerAnalysis` (blade mesh and rotor features), inherited by "FreeProp", "Pump", "DuctedPropeller", "DuctedRotorStatorPropulsor" (`requires` foam-extend: mixing plane) and their characteristic maps; "DuctAnalysis"; the propeller design, propulsion, pump/tunnel thruster performance and reverse engineering analyses (no OpenFOAM) |
| `dummies` | `src/addons/insight-dummies/test/features` | add-on example: "Dummy Analysis" and a fragment for "Numerical Wind Tunnel" |
| `fmu` | `src/addons/insight-fmu/test/features` | add-on insight-fmu |

`isAnalysisFeatureManifest` (built into `<build>/bin` with the tests) knows nothing about this list. Every call gets the registered directories as options `--dir <module>=<directory>`, because a manifest refers to manifests in other directories: `inherits OpenFOAMAnalysis` is resolved in the toolkit directory, and fragments of add-ons are found in the add-on directories. `check` additionally needs all of them to decide whether every loaded module is covered.

Rules for the `--dir` options of a manual call:

* For `list`, `generate`, `update`, `configs` and `run` of an OpenFOAM analysis: the directory of the analysis' module and the toolkit directory; plus the directories of all configured add-ons that extend this analysis (otherwise their fragments are ignored).
* For `check`: all registered directories. Restrict the loaded modules with `INSIGHT_FILTERMODULES` to the ones you pass, otherwise `check` reports the other loaded modules as not covered.

Without `--dir` options, the tool reads the registrations of the build tree it was built in from `<build>/test/analyses/manifest-dirs.txt` (written by CMake), and sets `INSIGHT_FILTERMODULES` to the modules configured in that build, if it is not set (the tool then executes itself again, because the modules are loaded before `main`). `--dirs-file <file>` reads another such file. So in a build tree, `bin/isAnalysisFeatureManifest check` or `bin/isAnalysisFeatureManifest gui` needs no options.

The easiest way to get the exact command line of your build is to let ctest print it:

```bash
cd <build>
ctest -V -N -R '^analysis_feature_manifests$'
```

In the examples below, the source tree is in `$SRC`, and the directories are kept in a shell variable:

```bash
SRC=~/insight            # InsightCAE source tree
DIRS="--dir toolkit=$SRC/src/toolkit/openfoam/test/features
      --dir genericmodules=$SRC/src/modules/generic/test/features"
export INSIGHT_FILTERMODULES=genericmodules
```

## Example: Setting Up the Tests of "Numerical Wind Tunnel"

This walks through the creation of `src/modules/generic/test/features/NumericalWindTunnel.features`, as it is in the sources.

**1. Register the directory.** Add the following line to `src/modules/generic/CMakeLists.txt`:

```cmake
insight_register_analysis_manifests(genericmodules test/features)
```

As long as the directory doesn't contain a manifest for an analysis of the module, list the analysis in `test/features/NOT_YET_COVERED`, one per line, with a reason:

```
"FileTemplate"   needs a template case; manifest pending
```

The gate test fails for analyses that are neither covered nor listed there.

When registering a module (e.g. an add-on library) with many analyses, `not-yet-covered` adds all its analyses, which have neither a manifest nor an entry yet, to this file. It takes the module label (as in its `.module` file) or the library name (`libdummies.so`, `dummies`) and keeps the existing entries:

```bash
isAnalysisFeatureManifest $DIRS not-yet-covered fmu                             # print the new file contents
isAnalysisFeatureManifest $DIRS not-yet-covered fmu --write                     # update <registered dir>/NOT_YET_COVERED
isAnalysisFeatureManifest $DIRS not-yet-covered fmu --reason "needs TRNSYS" -o NOT_YET_COVERED
```

The default reason is "manifest pending".

**2. Look at the features.** `list` shows all switches of the analysis with their values, defaults, and the condition under which they are active:

```bash
isAnalysisFeatureManifest $DIRS list "Numerical Wind Tunnel"
```
```
feature eval/allForces/includeBottomWall [bool] values: false true default: false
feature fluid/turbulenceModel [selectablesubset] values: LEMOSHybrid LRR ... realizableKE default: kOmegaSST
feature geometry/objects [labeledarray] values: #0 #1 #2 default: #1
feature geometry/verticalPlacement [selectablesubset] values: atHeight centered onCeiling onFloor default: onFloor
feature geometry/verticalPlacement/atHeight/height [selectablesubset] values: absolute relativeToDomain default: relativeToDomain if: geometry/verticalPlacement=atHeight
feature mesh/refinementZones [array] values: #0 #1 #2 default: #0
feature mesh/refinementZones/0/geometry [selectablesubset] values: box box_centered default: box_centered if: mesh/refinementZones=#1|#2
...
feature run/evaluateonly [bool] values: false true default: false
```

For arrays, the values are element counts: `#0` = empty, `#1` = one element, `#2` = two elements, and the default is the size in the default parameters (see [Feature Values](feature-manifest-reference.md#feature-values)). `mesh/refinementZones/0/geometry` belongs to the first element, so it is only active with `#1` or `#2`.

**3. Generate a skeleton.**

```bash
cd $SRC/src/modules/generic/test/features
isAnalysisFeatureManifest $DIRS generate "Numerical Wind Tunnel" -o NumericalWindTunnel.features
```

The skeleton lists every switch with all its values. The `library` line is filled in from the loaded modules, and OpenFOAM analyses get `inherits OpenFOAMAnalysis` (the switches of `OpenFOAMAnalysis`, such as `run/np`, are classified there, so they are not repeated). Inputs without a usable default are listed as a comment:

```
analysis "Numerical Wind Tunnel"
library  genericmodules
inherits OpenFOAMAnalysis

# necessary inputs without a usable default: provide them in a base parameter set
#   geometry/objects/0 [cadgeometry]
# base NumericalWindTunnel.base.ist

feature eval/allForces/includeBottomWall false true   # [bool] default=false
...
feature fluid/turbulenceModel LEMOSHybrid LRR LaheyKEpsilon Smagorinsky SpalartAllmaras WALE ...   # [selectablesubset] default=kOmegaSST
feature fluid/turbulenceModel/kOmegaSST/freeSurfaceProductionDamping enabled none   # [selectablesubset] default=none
...
feature geometry/objects #0 #1 #2   # [labeledarray] default=#1
feature mesh/refinementZones #0 #1 #2   # [array] default=#0
...
```

**4. Create the base parameter set.** Each configuration is applied on top of a base parameter set. It must provide the necessary inputs (here the geometry) and should make the case as small as possible, because there are many configurations. It only needs the deviations from the defaults. You can write it by hand, or save a parameter set from the workbench and delete everything that you didn't change. `NumericalWindTunnel.base.ist` uses a 1 m sphere (`sphere.stl` in the same directory) on a very coarse mesh:

```xml
<?xml version="1.0" encoding="utf-8"?>
<root>
	<subset name="geometry">
		<labeledarray name="objects" labelPattern="object%d">
			<cadgeometry name="object0" fileName="sphere.stl" source="file"/>
		</labeledarray>
	</subset>
	<double name="geometryscale" value="1"/>
	<subset name="mesh">
		<int name="nx" value="5"/>
		<int name="boxlevel" value="0"/>
		<int name="rearlevel" value="0"/>
		<int name="lmsurf" value="1"/>
		<int name="lxsurf" value="1"/>
		<int name="nlayer" value="0"/>
	</subset>
	<subset name="run">
		<int name="np" value="1"/>
	</subset>
	<analysis name="Numerical Wind Tunnel"/>
</root>
```

The file name in the `base` line is relative to the manifest. File names inside the base parameter set (like `sphere.stl`) are relative to the `.ist` file, as usual for parameter sets.

A parameter set file stores only the selected alternative of each selectable subset. If the manifest tests an array below an alternative, which the base does not select (e.g. `#2` of an array that only exists in a non-default alternative), its elements cannot be put into the base. Save a second parameter set with that alternative selected and its elements filled, and list it in an `alternatives` line (see [Feature Values](feature-manifest-reference.md#feature-values)). "Numerical Wind Tunnel" doesn't need one.

**5. Edit the manifest.** Classify each switch and add the rules for interfering features. The result:

```
analysis "Numerical Wind Tunnel"
library  genericmodules
inherits OpenFOAMAnalysis
base     NumericalWindTunnel.base.ist     # 1 m sphere, very coarse mesh

feature geometry/objects                           "#1" "#2"  restrict="at least one object is needed"
feature geometry/verticalPlacement                 atHeight centered onCeiling onFloor
feature geometry/verticalPlacement/atHeight/height absolute relativeToDomain

feature mesh/longitudinalSymmetry                  false true
feature mesh/refinementZones                       "#0" "#1"  restrict="one zone exercises the zone code"
feature mesh/refinementZones/0/geometry            box box_centered
value   mesh/nlayer                                0 2

feature operation/inflow                           cyclicBC homogeneousInflow
feature operation/boundaryConditions/bottomWall    fixedBottomWall movingBottomWall bottomSymmetryPlane
feature operation/boundaryConditions/sides         fixedSideWalls sideSymmetryPlane sideOutlet
feature operation/boundaryConditions/topWall       fixedTopWall movingTopWall topSymmetryPlane

# factory-backed: representatives only, all models are covered by the case element tests
feature fluid/turbulenceModel                      kOmegaSST realizableKE SpalartAllmaras  open
ignore  fluid/turbulenceModel/*/freeSurfaceProductionDamping  reason="only relevant for VOF"

feature eval/allForces/includeBottomWall           false true                  scope=eval
feature eval/allForces/includeTopWall              false true                  scope=eval
feature eval/evaluateMeanResistance                false true                  scope=eval
feature eval/referenceAreaProjectionDirection      frontal lateral vertical    scope=eval

interact mesh/longitudinalSymmetry operation/boundaryConditions/sides geometry/verticalPlacement
```

What was changed compared to the skeleton:

* `geometry/objects`: `#0` (empty array, no object) makes no sense, so it is removed. A closed feature must list all its values, so the omission needs `restrict="<reason>"`.
* `mesh/refinementZones`: one zone (`#1`) is enough to exercise the code of the zones; `#2` (two zones) would only double the effort.
* `fluid/turbulenceModel` is a selection filled from a factory (all registered turbulence models). It is marked `open`, and only three representatives are tested. The models themselves are tested by the case element tests. The `freeSurfaceProductionDamping` switches below the models are not relevant for this analysis and are ignored with one glob.
* `mesh/nlayer` is not a switch, but the layer generation is a separate code path, so it is varied as a `value`.
* The `eval/...` features only affect the evaluation: `scope=eval` takes them out of the setup tests and into the `evlNN` tests.
* The longitudinal symmetry plane, the side boundary conditions and the vertical placement act on the same patches, so all their combinations are covered (`interact`), not only the pairs.
* `base` refers to the base parameter set from step 4.

In the source tree, all lines except `analysis`, `library`, `base` and the reference are in the abstract manifest `NumericalWindTunnelBase` (`NumericalWindTunnelBase.features`), which "Numerical Wind Tunnel" inherits. "Simplified Ship Analysis" (add-on insight-simpleship) derives from the wind tunnel in C++ and inherits the same abstract manifest with its own base parameter set (a box hull). Move the features into an abstract manifest like this, as soon as a second analysis shares them.

If the analysis checks its invalid combinations as constraints of the supplemented input data (see "Constraints of the Input Data"), there is nothing to curate: `configs` learns them (see "Invalid Combinations: Learned Constraints" below). Otherwise, if a combination of values is invalid, add an `exclude` rule, e.g. `exclude mesh/longitudinalSymmetry=true operation/boundaryConditions/sides=sideOutlet reason="..."`. The generator never combines these values, and one negative test (`negNN`) checks that the analysis rejects the combination with an error. A configuration that broke once can be pinned with `regression "<name>" <path=value>...`.

**6. Check the manifest and generate the configurations.**

```bash
isAnalysisFeatureManifest $DIRS configs NumericalWindTunnel.features            # print only
isAnalysisFeatureManifest $DIRS configs NumericalWindTunnel.features --write    # writes NumericalWindTunnel.configs
```

The header of the written file shows the size of the problem:

```
# factors: 14, required tuples: 550, configurations: 38
analysis "Numerical Wind Tunnel"
openfoam yes
modules genericmodules
config cfg01 positive "" fluid/turbulenceModel=SpalartAllmaras geometry/objects=#1 ...
...
config smk01 smoke default
config smk02 smoke "all on" geometry/objects=#2 mesh/longitudinalSymmetry=true mesh/refinementZones=#1 mesh/refinementZones/0/geometry=box
config evl01 eval "" eval/allForces/includeBottomWall=false ... eval/referenceAreaProjectionDirection=vertical
...
```

Commit the manifest, the base parameter set, the alternatives parameter sets (if any), their input files and the `.configs` file. Errors in the manifest (unknown paths, missing values of closed features, unclassified switches, ...) are reported with file and line.

**7. Run the tests.** CMake reconfigures automatically when a manifest or a `.configs` file changes:

```bash
cd <build>
ninja                                        # or make
ctest -R analysis_feature_manifests          # gate test
ctest -R analysis_NumericalWindTunnel -j8    # 38 configurations per OpenFOAM version
```

A single configuration can also be run directly. The work directory keeps the case and contains `configuration.ist`, the complete parameter set of the configuration, so a failing configuration can be rerun and debugged with `analyze`:

```bash
isAnalysisFeatureManifest $DIRS run \
    $SRC/src/modules/generic/test/features/NumericalWindTunnel.features cfg07 \
    --ofe OFesi2112 --workdir /tmp/nwt_cfg07
cd /tmp/nwt_cfg07 && analyze configuration.ist
```

Exit code 0 means passed, 77 skipped (e.g. the OpenFOAM version is too old for a `requires` line), anything else failed.

**Debugging a failing configuration.** `ctest-rerun` runs a test of the build tree with the command line, environment and working directory, which ctest uses for it (taken from `ctest --show-only=json-v1`). So a single debugger run configuration covers all tests: in Qt Creator, add one run configuration with the executable `<build>/bin/isAnalysisFeatureManifest` and the arguments `ctest-rerun`, run `ctest`, set breakpoints and start the debugger.

```bash
isAnalysisFeatureManifest ctest-rerun                  # the first failed test of the last ctest run
isAnalysisFeatureManifest ctest-rerun --list           # the failed tests, numbered
isAnalysisFeatureManifest ctest-rerun 2                # the second of them
isAnalysisFeatureManifest ctest-rerun analysis_NumericalWindTunnel_cfg07_OFesi2112
isAnalysisFeatureManifest ctest-rerun NumericalWindTunnel_cfg07   # regex, has to match one test
```

The failed tests are read from `<build>/Testing/Temporary/LastTestsFailed.log`; `--build-dir` selects another build tree than the one of the executable. The analysis runs in the process of the tool, so breakpoints in the analysis and module code are hit. Because the module libraries are loaded before `main`, the tool executes itself once more, when the test needs another `INSIGHT_FILTERMODULES` (the debugger follows the exec). Solvers, `mpirun` and other external programs are separate processes, which the debugger doesn't follow. Tests with another executable (e.g. `analysis_coveringarray`) are executed by exec. In the GUI, the configuration table shows the test name of each configuration (with the selected OpenFOAM version); Ctrl+C or "Copy test name" in the context menu copies the names of the selected configurations, "Copy debug arguments" the complete `ctest-rerun <name>`.

**8. Smoke and reference runs (optional).** The smoke configurations are already in the `.configs` file. To run them:

```bash
cmake -DINSIGHT_TEST_ANALYSIS_SMOKE=ON -DINSIGHT_TEST_ANALYSIS_REFERENCE=ON .
ctest -L analysis-smoke -R NumericalWindTunnel -j8
```

A reference run needs a `reference` and at least one `expect` line. "Numerical Wind Tunnel" computes the drag of a sphere on a finer mesh (`NumericalWindTunnel.reference.ist`, with `sphere_fine.stl`) on 4 cores:

```
reference "sphere drag" base=NumericalWindTunnel.reference.ist geometry/verticalPlacement=centered operation/boundaryConditions/bottomWall=fixedBottomWall run/np=4
expect    "sphere drag" forcesAllObjects/cr  0.144  tol=0.1
```

A reference with its own `base=` still gets the unselected alternatives from the manifest's `alternatives` files. The result path is the path of the scalar result element in the result set (subsections separated by `/`). The expected value 0.144 is a regression baseline of this setup on OFesi2112, not the experiment: a fully turbulent steady RANS has no laminar separation and behaves like the supercritical regime (measured c<sub>D</sub> = 0.1...0.2), not like the subcritical one (0.47). After changing the manifest, regenerate the `.configs` file (`configs --write`), then:

```bash
ctest -L analysis-reference -R NumericalWindTunnel -V
```

## Invalid Combinations: Learned Constraints

The pairwise generation combines feature values freely, also invalid ones. Instead of an `exclude` rule per invalid combination in the manifest, the constraints of the analysis' supplemented input data (`require`, `ConstraintViolation`) are used as an oracle:

1. `configs` builds the supplemented input data of every positive configuration (not the case; without the timeout `--oracle-timeout`, default 60 s per configuration).
2. A configuration rejected with a constraint id yields the forbidden combination: the blamed paths (or, without blame, the assignments, which can not be removed without lifting the violation), plus the factors whose base value is involved (with the values that keep the violation, e.g. `anArray2=#2`). The combination is verified to be rejected on its own.
3. The combination is excluded from the positive configurations, the generation is repeated until all positive configurations are accepted.
4. One negative configuration per learned constraint (`vioNN`) checks, that the input data is rejected with this id.

The learned constraints are written to the `.configs` file:

```
learned dummy.twoNeedsArray approved technical "selsubset \"two\" needs at least one element in anArray" anArray=#0 selsubset=two
...
config vio01 negative "selsubset \"two\" needs at least one element in anArray" anArray=#0 selsubset=two
issue vio01 dummy.twoNeedsArray technical
```

The oracle is part of the code under test, so its faults must not hide:

* **New constraints need approval.** A newly learned constraint is marked `NEW`. The check (`analysis_feature_manifests`) fails, until it is reviewed and approved (`accept-constraints`, or *Accept constraints* in the GUI). An over-strict or wrong check would otherwise silently remove valid combinations from the tests.
* **Only constraints are learned.** Any other error in the input data computation (a bug in the SID) is reported as an error of the generation and of the run ("input data computation failed"), the configuration stays in the set.
* **Counter-check.** A `vioNN` test runs the setup a second time without the validation (`INSIGHT_SKIP_INPUT_VALIDATION=1`): "confirmed by setup", if the setup fails; "UNCONFIRMED", if it succeeds (over-strict, or a semantic constraint; reported, the test passes); not possible for constraints in deferred quantities. Semantic constraints have no counter-check.
* **Validation gaps.** A positive configuration, whose input data was accepted, but whose setup fails, is reported as "VALIDATION GAP": a bug, or a check that belongs into the SID.
* **Stale constraints.** A learned constraint, which is no longer violated (the validation was relaxed), is dropped on regeneration.

The checks of the generation and `run` use the constraints of the `.configs` file; `configs` (with the oracle) and `check` verify them against the analysis. `--no-oracle` uses the constraints of the file as they are. `oracle off` in the manifest header switches the oracle off for analyses whose supplemented input data is too expensive (then `exclude` rules are needed). `exclude` rules remain available in any case, e.g. for fragments.

## Changing an Analysis

When you add or change a switch in a PDL, the gate test `ctest -R analysis_feature_manifests` fails and prints the line to add. Then:

```bash
isAnalysisFeatureManifest $DIRS update path/to/X.features --in-place   # adds "# NEW" lines, marks STALE entries
# edit: keep as feature / turn into ignore, maybe add exclude/interact rules,
#       remove the NEW markers
isAnalysisFeatureManifest $DIRS configs path/to/X.features --write     # regenerates X.configs
```

In the GUI (see below), the same steps are: open the manifest, *Update (NEW/STALE markers)* or *Classify all unclassified*, curate the red rows of the feature table, *Write .configs*.

Commit the manifest and the `.configs` file together with the code change.

## Add-ons

An add-on registers its manifest directory like a module. If the add-on is not configured, it registers nothing, so its manifests and tests don't exist. A configured add-on adds its tests (label `addon-<name>`), also from `INSIGHT_ADDON_DIRECTORIES`. Tests run with `INSIGHT_FILTERMODULES=<module> <required modules>`.

An add-on that extends a core analysis, for example by registering an additional turbulence model, doesn't edit the core manifest. It ships a *fragment* in its own manifest directory instead. Example `src/addons/insight-dummies/test/features/NumericalWindTunnel.dummies.features`:

```
extend   "Numerical Wind Tunnel"
library  dummies
feature  fluid/turbulenceModel  kEpsilon        # adds a value to an open feature
interact fluid/turbulenceModel operation/inflow
```

A fragment gets its own `<Analysis>.<addon>.configs`. These configurations only cover the combinations that involve the values the fragment adds, plus the 3-way and larger combinations of its `interact` rules. All other combinations are already covered by the analysis' own configurations, which stay the same whether or not the add-on is present. The gate test also runs with only the core modules loaded (`analysis_feature_manifests_core`).

To work on a fragment manually, `$DIRS` must also contain the add-on directory and the analysis' module directory:

```bash
DIRS="$DIRS --dir dummies=$SRC/src/addons/insight-dummies/test/features"
export INSIGHT_FILTERMODULES="genericmodules dummies"
isAnalysisFeatureManifest $DIRS configs \
    $SRC/src/addons/insight-dummies/test/features/NumericalWindTunnel.dummies.features --write
```
