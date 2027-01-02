# Feature Manifest Reference
## Paths

Paths are parameter paths with two extensions:

* below a selectable subset, the next segment is the **key of the alternative**: `geometry/verticalPlacement/atHeight/height`;
* below an array, the next segment is the **element index**: `mesh/refinementZones/0/geometry`.

A feature below an alternative or array element is only active when its parent has a matching value. The generator handles this automatically, so you don't write constraints for it. Element `0` of an array is described by the array prototype, and its features are active for `#1` and `#2`. The values of an array feature are explained in [Feature Values](#feature-values).

Further elements of the base parameter set (and of the alternatives files) can be addressed by their index as well, e.g. `geometry/1/role`. Element i is active when the array has more than i elements. Unlike the switches of element `0`, those of further elements need not be classified: list only the ones you want to vary. This is meant for arrays whose elements have fixed tasks, e.g. the geometry pieces of a channel (wall, inlet, outlet, insert), where the cardinality is ignored and individual pieces change their role.

* The elements of a labeled array are ordered by their labels, not by their position in the file: with the labels `wall`, `inlet`, `outlet` and `insert`, `inlet` is element `0`, `insert` `1`, `outlet` `2` and `wall` `3`. `isAnalysisFeatureManifest list` shows the paths of the elements, which the default parameters contain.
* A switch below an ignored (or otherwise not varied) parent has the value of the base. If that parent lies below an alternative which the base does not select, its value is taken from the alternatives files, as soon as a configuration selects the alternative (e.g. an ignored array of thermal boundary conditions below `thermalTreatment/solve`).

## Manifest Format

One directive per line. `#` followed by a space starts a comment. Tokens with spaces are double-quoted.

| Directive | Meaning |
|---|---|
| `analysis "<Name>"` | manifest of an analysis (type name as in `analyze --list-analyses`) |
| `abstract <Name>` | shared manifest, used through `inherits` (e.g. `OpenFOAMAnalysis`) |
| `extend "<Name>"` | fragment of another module for an analysis (see add-ons) |
| `library <module>` | module providing the analysis (label of its `.module` file); checked |
| `inherits <Name>...` | merge abstract manifests (which may inherit further ones, e.g. the ship add-on: `ShipMeshBasedAnalysis` → `ShipBase` → `TwoPhaseShipBase` → `FixedShip`, following the C++ class hierarchy); lines of the inheriting manifest override them per path: a `feature`/`value` line replaces the inherited one, an `ignore` line removes the inherited entries it matches |
| `base <file>.ist` | parameter set applied before each configuration; only deviations from the defaults are needed. Must provide necessary inputs such as geometry, and should make the case small |
| `alternatives <file>.ist...` | parameter sets, which provide the content of selectable subset alternatives that the base does not select (e.g. array elements below them); see [Feature Values](#feature-values). May be repeated; also allowed in abstract manifests and fragments. A parameter set file is bound to the analysis it was saved for, so analyses sharing an abstract manifest still need their own `base` and `alternatives` files |
| `requires ofversion>=655 exe=<prog> module=<m>` | precondition; if it is not met, the test is skipped |
| `seed <n>` | seed of the covering array generator (default 1) |
| `feature <path> <values...> [open] [restrict="..."] [scope=mesh\|case\|eval]` | switch to vary |
| `value <path> <values...>` | non-switch parameter with representative values (e.g. `mesh/nlayer 0 2`) |
| `ignore <glob...> [reason="..."]` | not varied (`*` matches any characters, including `/`) |
| `oracle off` | header: no input data validation during the generation (no learned constraints) |
| `exclude <path=v[\|v]>... reason="..."` | invalid combination: never generated; one negative test checks that the analysis rejects it with an error |
| `interact <path>...` | coupled features: all combinations are covered (all triples above 64 combinations) |
| `regression "<name>" <path=v>...` | fixed configuration, always tested |
| `check script=<file> [scope=case\|eval]` | extra check: `bash <file> <workdir> "<assignments>"`; 0 = ok, 77 = skip. `scope=case` (default) runs after the case setup tests, `scope=eval` after the full runs (smoke, eval, reference) |
| `smoke <path=value>...` | overrides for the smoke and eval runs, to keep them short (derived manifests override inherited lines per path) |
| `reference "<name>" [base=<file>.ist] [<path=value>...]` | validated configuration for a reference test; without `base`, the manifest's base is used. Analysis manifests only |
| `expect "<reference>" <result path> <value> [tol=<rel>] [abs=<abs>]` | expected scalar result (path as in the result set, e.g. `forcesAllObjects/cr`); passes if within one of the tolerances. Each reference needs at least one `expect` line (of either form) |
| `expect "<reference>" results=<file>.isr [tol=<rel>] [abs=<abs>]` | stored reference result set, usually a subset of the results (see [Reference Result Sets](#reference-result-sets)); every element in it is compared with the element of the same path in the results of the run. The tolerances are the default for all its elements |
| `tolerance "<reference>" <result path> [tol=<rel>] [abs=<abs>]` | tolerance of the elements at and below a path of the reference result sets of a reference (the longest matching path wins), e.g. a looser one for a curve: `tolerance "sphere drag" forces/cd_history tol=0.05` |

## Reference Result Sets

A reference result set is an `.isr` file next to the manifest, by convention `<Name>.references/<reference>.isr` (the parameter set of the reference can be put there, too). It contains only the result elements that are compared. Elements of the run that are not in it are ignored. Comparison rules per element type:

| Element | Comparison |
|---|---|
| scalar | value; relative tolerance refers to the reference value |
| vector | each component; relative tolerance refers to the magnitude of the reference vector |
| table | the columns of the reference (by heading) and its rows (by row label, or by index, when the reference has no row labels: then the row counts must agree); relative tolerance refers to the largest magnitude of the reference column |
| attribute table | the attributes of the reference (by name): numbers within the tolerance, texts exactly |
| chart, polar chart | the curves of the reference, matched by their plain text label (unlabelled curves by position). The curve of the run is interpolated linearly at the x values of the reference, which have to lie within its x range; the largest deviation is compared, the relative tolerance refers to the y range of the reference curve. If x of the run is not monotonic, the curves are compared point by point and need the same number of points |
| section | the children of the reference, recursively |
| comment, image, file, video | presence only |

A missing element, a missing curve, column or attribute, or an element of another type fails the test. The reference test prints one line per compared value.

Create and edit the reference result sets with the result set editor:

* from the results of a run: *Results → Edit copy as reference result set...* in the workbench or in `isResultTool`, or `isResultTool -e results.isr` (e.g. the `results.isr` in the work directory of a reference test; the configurations panel of `isAnalysisFeatureManifest gui` opens it in `isResultTool`). Check the elements to keep and use *Keep only checked*. The input parameters are not taken over.
* from scratch: `isResultTool --new <file>.isr` or *Results → New result set...*; in the manifest editor, the context menu of an `expect ... results=` line opens or creates the file.
* values of scalars, vectors, tables and attribute tables are changed with *Edit value...* (tables as tab-separated text, e.g. pasted from a spreadsheet). *Add* inserts sections, scalars, vectors, tables, attribute tables, and curves from CSV/ASCII data files (e.g. measurements), either into the selected chart or into a new one. Curves are compared by label: give the imported curve the label of the curve of the run.

`isResultTool <results.isr> --compareWith <reference>.isr --tol <rel> [--abs <abs>] [--tolerance <path>:<rel>[:<abs>]]` compares an existing result set without running the analysis (exit code 1 on deviations).

## Feature Values

The values of a `feature` line depend on the kind of the switch (shown in brackets by `list` and in the skeleton comments):

| Kind | Values | Example |
|---|---|---|
| `bool` | `false true` | `feature mesh/longitudinalSymmetry false true` |
| `selectablesubset`, `selection` | keys of the alternatives | `feature geometry/verticalPlacement atHeight centered onCeiling onFloor` |
| `array`, `labeledarray` | number of elements, written `#<n>`: `#0` (empty), `#1` (one element), `#2` (two elements) | `feature mesh/refinementZones #0 #1` |

Array sizes:

* `#0`, `#1` and `#2` are the only values. The interesting cases are "no element", "one element" and "more than one element"; more elements would not exercise other code. Other sizes are rejected as unknown values.
* The default (`default=#1` in the skeleton) is the number of elements in the default parameters of the analysis.
* A configuration uses the first n elements of the array in the base parameter set; surplus elements are removed. Elements are never copied, because identical elements (e.g. two objects at the same place) are mostly nonsense input.
* The base parameter set therefore has to provide meaningful elements for the largest tested size, e.g. two objects at different places for `geometry/objects #1 #2`. The manifest check reports an error, if it provides fewer elements than a tested size of 2 or more.
* An array below a selectable subset alternative, which the base parameter set does not select, cannot be filled in the base: a parameter set file stores only the selected alternatives. Save a second parameter set of the analysis with this alternative selected and its array elements filled (in the workbench), and list it in an `alternatives` line. See [Arrays in Unselected Alternatives](#arrays-in-unselected-alternatives).
* Elements, which are added because the base array is too short (e.g. `#1` with an empty base array, or a path into an element that is not there), get the default values.
* `#` is only a comment when a white space follows it, so `#1` needs no quotes (`"#1"` is equivalent). In `exclude`, `regression`, `smoke` and `reference` lines, sizes are written in the same way, e.g. `geometry/objects=#2`.

Rules for features:

* A closed feature (bool, selection, subset, array) lists **all** its values, unless `restrict="<reason>"` explains the omission.
* `open` marks factory-backed selections, such as turbulence models. Only the listed representatives are tested, and values that are not available (module not loaded) are skipped with a warning. Coverage of all factory entries is the job of the case element tests.
* `scope=eval`: the feature only affects the evaluation. It is not varied in the case setup tests. (`scope=mesh` is accepted for documentation and currently treated like `case`.)
* Every reachable switch must be classified as `feature`, `value` or `ignore`. Switches below unlisted alternatives (or below ignored parents) are unreachable and need no line.

### Arrays in Unselected Alternatives

Example from the add-on `insight-dummies`: the selectable subset `selsubset` has the default `one`. The alternative `two` contains the array `values`, and the manifest tests up to two elements:

```
base          DummyAnalysis.base.ist
alternatives  DummyAnalysis.alternatives.ist

feature selsubset              one two
feature selsubset/two/values   #0 #1 #2
```

`DummyAnalysis.alternatives.ist` selects `two` and provides two elements:

```xml
<root>
	<selectableSubset name="selsubset" value="two">
		<string name="s" value="from alternatives"/>
		<array name="values">
			<double name="0" value="10"/>
			<double name="1" value="20"/>
		</array>
	</selectableSubset>
	<analysis name="Dummy Analysis"/>
</root>
```

How the alternatives files are used:

* After the base parameter set is read, every selectable subset whose selection in an alternatives file differs from the base gets the content of that alternative (all its parameters, including nested arrays and subsets). The selection of the base itself is not changed.
* Where an alternatives file selects the same alternative as the base, the content of the base is kept, and nested subsets inside it (also inside common array elements) are compared in the same way.
* Everything else in an alternatives file is ignored, so it can be a complete parameter set saved from the workbench. Like the base, it only needs the deviations from the defaults, and its file names are relative to the file.
* When a configuration selects such an alternative (e.g. `selsubset=two selsubset/two/values=#2`), it gets the content from the alternatives file and uses the first n elements of the arrays in it, as with the base.
* `alternatives` takes one or more files and may be repeated. Abstract manifests and fragments can list files too, which are used along the inheritance chain (the files of a fragment, after those of the analysis). If several files provide the same alternative, the first one is used and the check warns about the others.
* The check reports an error, if a file does not exist or is for another analysis. It warns if a file contributes no alternative, because it selects the same alternatives as the base.
* If an array below an unselected alternative has fewer elements than a tested size, the error message points to the `alternatives` line instead of to the base.
* The alternatives also apply to references with their own `base=` file.

## Commands of isAnalysisFeatureManifest

All commands take the `--dir <module>=<directory>` options (or `--dirs-file <file>`) first (see above); `-v` prints more details.

| Command | Purpose |
|---|---|
| `list <analysis>` | all features and parameters with their values, defaults and activation conditions |
| `generate <analysis> [--library <m>] [--inherits <name>]... [-o <file>]` | manifest skeleton with every switch and all its values |
| `update <manifest> [--in-place]` | adds `# NEW` lines for unclassified switches, marks `STALE` entries |
| `check [--tree-root <dir>] [--no-configs] [--no-oracle] [--oracle-timeout <s>]` | checks all manifests of the given directories, coverage of all loaded analyses, and whether the `.configs` files are up to date (incl. the learned constraints, verified against the analyses, and their approval). With `--tree-root <build>`, modules that are not part of this build tree (e.g. installed elsewhere) are not reported |
| `configs <manifest> [--write] [--no-oracle] [--oracle-timeout <s>]` | generates the test configurations (prints them, or writes `<manifest>.configs`); learns the constraints of the input data validation (see "Invalid Combinations: Learned Constraints") |
| `accept-constraints <manifest> [<id>...]` | approves the `NEW` learned constraints in the `.configs` file (all or the given ids), after reviewing them |
| `run <manifest> <id> [--ofe <name>] [--workdir <dir>] [--case-from <dir>]` | runs one configuration; exit code 77 = skipped. `--case-from` is the case evaluated by `evlNN` configurations (the work directory of `smk01`) |
| `ctest-rerun [<n> \| <test name or regex>] [--list] [--build-dir <dir>]` | runs a ctest of the build tree (default: the first failed one) with its command line and environment, for debugging with one run configuration |
| `gui [<manifest>...]` | graphical curation, covers all the commands above (default without a command, if the tool is built with the GUI components) |

## GUI

`isAnalysisFeatureManifest gui` (or the tool without a command) opens a window for creating and curating manifests. It is built when the GUI components (`toolkit_gui`) are built.

* **Manifest directories** (left): the registered modules with their manifests, their `NOT_YET_COVERED` entries and, in red, the analyses without manifest. The context menus generate a manifest (`generate`), add an analysis or all uncovered analyses of a module to `NOT_YET_COVERED` (`not-yet-covered`), and edit or remove entries. *Check all* runs the gate test (`check`) on the saved files; the result is listed in *Repository check* and marked in the tree.
* **Manifest editor** (one tab per manifest):
    * the *feature table* lists every switch of the analysis (`list`), nested below the switch that activates it, with its classification: `feature`, `value`, `ignored` (by which pattern), `inherited` (from an abstract manifest), `UNCLASSIFIED` (reachable, needs a line), `unreachable`, `STALE` (a line referring to an unknown path). *Needs attention* shows only the rows to curate. Double click or the context menu edits the classification: tested values, `open`, `restrict` reason, `scope`, ignore pattern (also as glob below the parent), or removes the line. Inherited lines are overridden by a line in this manifest;
    * *Rules*: `exclude`, `interact` and `regression` lines, edited in dialogs, which offer the classified paths and their listed values;
    * *Setup & references*: the other directives (`base`, `alternatives`, `requires`, `seed`, `smoke`, `check`, `reference`, `expect`, `inherits`), with file choosers for the parameter sets. *Open in workbench* (also *Parameter sets* in the editor's toolbar) lists the parameter sets used by the configurations: the base (for a fragment: the one of the extended analysis), the alternatives files along the inheritance chain and the bases of references; each is opened in its own workbench window, or all at once. The context menu of a `base`, `alternatives` or `reference` line opens its files;
    * the *text* of the manifest: every action edits only its own line, comments are kept, and the edits can be undone in the text. Direct typing is checked after a short pause: the table, the rules and the diagnostics follow the text. *Update (NEW/STALE markers)* does the same as `update`, *Classify all unclassified* adds feature lines with all values (without markers), *Remove markers* removes the NEW/STALE markers after the review;
    * *Diagnostics*: the problems of the unsaved text; a click goes to the line or selects the feature;
    * *Configurations & runs*: the configurations of the current text (`configs`), with factors, required tuples and the state of the `.configs` file, the changes against it (new, changed, removed configurations) and *Write .configs*. *Validate input data* regenerates with the input data validation of the analysis and lists the learned constraints (`NEW` ones are approved with *Accept constraints*); *Regenerate* uses the constraints of the last validation or of the `.configs` file. The result column marks validation gaps, rejected input data and unconfirmed constraints. Selected configurations, or all of the selected kinds, run as `isAnalysisFeatureManifest run` subprocesses (OpenFOAM version, number of processors, work directories; `run/np` is respected, `evlNN` wait for `smk01`). Runs need the saved manifest and an up to date `.configs` file; the GUI offers to save and write them. The context menu opens the work directory or its `configuration.ist` in the workbench and copies the commands to reproduce a run.

The test `analysis_manifest_gui` (created when the add-on insight-dummies is configured) edits a copy of `DummyAnalysis.features` offscreen through the functions of the GUI, writes its configurations and runs two of them.

## Notes

* OpenFOAM analyses that override `operator()` and ignore `run/preprocessonly` (e.g. "Parallel Efficiency") run completely in the configuration tests, so their base parameter set must keep them tiny.
* `run/limitTimeSteps` (expert parameter of all OpenFOAM analyses) sets `endTime` to `startTime + n·deltaT` and makes the solver write the last time step. With an adjustable time step (`adjustTimeStep` in the controlDict), where `deltaT` is only the initial step, it sets `stopAt nextWrite` with a write every n time steps instead. Analyses with their own solver loop may ignore it.
* OpenMPI binds the processes of concurrent tests to the same cores. The tests therefore pass `INSIGHT_TEST_MPIRUN_ARGS` (default `--bind-to none`) via `INSIGHT_ADDITIONAL_MPIRUN_ARGS`, and a configuration with `run/np=N` reserves N ctest processors.

## ctest Labels and Test Names

Labels: `analysis-manifest` (gate tests), `analysis-config` (case setup tests), `analysis-smoke`, `analysis-reference`, `module-<module>`, `addon-<name>`, `openfoam`. Example: `ctest -L module-genericmodules -j8`.

Test names: `analysis_<manifest>_<id>[_<OpenFOAM version>]`, where the id tells the kind: `cfgNN` (pairwise), `negNN` (excluded combination, must be rejected), `vioNN` (learned constraint, the input data must be rejected with its id), `regNN` (regression), `smkNN` (smoke), `evlNN` (evaluation features), `refNN` (reference).
