# OpenFOAM Support Tools

InsightCAE comes with a number of programs and scripts that help with OpenFOAM cases, whether they were created by a simulation app or not. Each program prints its full list of options with `--help`.

The ParaView launchers `isofPV` and `isofPVRemote` are described in [Launching ParaView](openfoam-apps.md#launching-paraview). The OpenFOAM utilities, boundary conditions and function objects that InsightCAE adds to OpenFOAM itself are described in [Extensions to Backend Tools](../extensions_to_tools/insightcae-extensions.md).

The graphical programs (`isofCaseBuilder`, `isofCleanCase`, `isofExecutionManager`, `isofPlotTabular` and `isofManageFunctionObject`) are only available if InsightCAE was built with its GUI components; `isofCaseBuilder` is not available on Windows.

## Case Setup GUI: isofCaseBuilder

`isofCaseBuilder` composes an OpenFOAM case interactively from the available [case elements](index.md#case-element): numerics, turbulence model, physical properties, boundary conditions and so on. It writes the dictionaries of the case and can then run it. The configuration is saved in a case builder file (`*.iscb`).

```bash
isofCaseBuilder                  # start the GUI
isofCaseBuilder setup.iscb       # open a saved configuration
```

The case can also be created without the GUI:

| Option | Description |
|---|---|
| `-b`, `--batch` | create the case from the given input file |
| `-r`, `--batch-run` | create the case and run it |
| `-s`, `--skipbcs` | skip the boundary condition configuration, i.e. create the case configuration before meshing |
| `-o`, `--write-only FILE` | in batch mode, write only the given files |
| `--ofe NAME` | use the given OpenFOAM environment |

Several input files can be given; each one is appended to the active configuration. Parameter values can be overridden with the same `--bool`, `--selection`, `--string`, `--path`, `--double`, `--vector` and `--int` options as in [`analyze`](analyze.md#changing-parameters).

## Execution Monitor: isofExecutionManager

`isofExecutionManager` manages the execution of an OpenFOAM case, locally or on a remote host. It uses the same remote configuration file (`meta.foam`) as the workbench's [remote execution](remote-execution.md). Started without action options in a case directory, it opens a window with the status, log and progress of the case, a command queue and buttons for transferring data between the local and the remote directory.

The same actions are available on the command line, e.g.:

| Option | Description |
|---|---|
| `--create-connection` | select the server and the remote directory in a dialog and write the remote configuration |
| `-T`, `--create-remote-temp SERVER` | create a unique remote directory on `SERVER` and store it in the configuration |
| `-r`, `--sync-remote` | copy the local case to the remote location |
| `-l`, `--sync-local` | copy from the remote location into the local case |
| `-t`, `--skip-timesteps` | exclude time steps when copying to the local directory |
| `-q`, `--command CMD` | add a command to the remote execution queue |
| `-w`, `--wait` | wait until the command queue is completed |
| `-c`, `--cancel` | cancel all queued remote commands |
| `-D`, `--list-remote` | list the contents of the remote directory |
| `-x`, `--clean` | remove the remote case directory from the server |
| `-M`, `--mount-remote` / `-U`, `--unmount-remote` | mount the remote directory locally with `sshfs` / unmount it |

## Plotting Tabular Output: isofPlotTabular

`isofPlotTabular` plots tabular text output, such as the data files of OpenFOAM function objects in `postProcessing/`. Use `-` as the file name to read from standard input.

```bash
isofPlotTabular postProcessing/forces/0/force.dat
```

| Option | Description |
|---|---|
| `-a`, `--avg-fraction F` | fraction of the data over which the moving average is computed |
| `-o`, `--csv-output-file FILE` | write the final values to a CSV file |

The shell aliases in `insight_isofplottabular_aliases.sh` concatenate all time directories of a function object and plot them, e.g. `isplf <forcesFunctionObject>` for forces and `isplrb` for rigid body motion.

## Clean Case Directories: isofCleanCase

`isofCleanCase` removes the data of an OpenFOAM run from a case directory. Without cleaning options, it opens a dialog to select what to remove. The workbench opens the same dialog with its "Clean" button.

```bash
isofCleanCase                 # dialog for the current directory
isofCleanCase -c -d mycase    # show what "clean all" would remove
```

| Option | Description |
|---|---|
| `-t`, `--clean-timesteps` | remove all time directories |
| `-0`, `--keep-first-time` | keep the first time directory |
| `-s`, `--clean-post` | remove post-processing directories |
| `-r`, `--clean-proc` | remove processor directories |
| `-i`, `--clean-inconsistent-parallel-times` | remove inconsistent parallel time directories |
| `-c`, `--clean-all` | remove time steps, post-processing data, processor directories and the `constant` and `system` directories |
| `-d`, `--dry-run` | only print what would be removed |
| `-p`, `--pack` | pack the case into an archive before cleaning (name set with `--pack-file`) |
| `-o`, `--ofe NAME` | use the given OpenFOAM environment instead of the detected one |

The case directory is given as an argument (or with `-l`, `--case-dir`); default is the current directory.

## Evaluating Function Objects: isofManageFunctionObject

`isofManageFunctionObject` evaluates the output of the function objects that are defined in `system/controlDict` of a case, and renders it into a report, the same way as the simulation apps do. Only function object types for which InsightCAE has an evaluator are processed; `-l` shows which ones these are.

```bash
isofManageFunctionObject -l              # list the function objects and whether they can be evaluated
isofManageFunctionObject                 # evaluate all into functionObjectEvaluation.isr / .pdf
isofManageFunctionObject -f forces -o forceReport
```

| Option | Description |
|---|---|
| `-c`, `--case-dir DIR` | case directory (also as positional argument; default: the current directory) |
| `-l`, `--list` | list the function objects and exit |
| `-f`, `--function NAME` | evaluate only this function object (can be repeated) |
| `-o`, `--output STEM` | file name stem of the report (default `functionObjectEvaluation` in the case directory) |
| `-x`, `--skiplatex` | write only the LaTeX source of the report, no PDF |
| `--ofe NAME` | OpenFOAM environment to use |
| `-E`, `--edit` | open an editor window to change the function objects or to add new ones from templates |

When the editor saves, it rewrites `system/controlDict` and keeps the previous version as `controlDict.bak`. Comments in `controlDict` are lost.

## Parsing Solver Logs: isofParseSolverLog

`isofParseSolverLog` reads OpenFOAM solver log files and extracts the same progress variables that the workbench plots (residuals, continuity errors, forces, ...). The result is a CSV table with `;` as separator: the first column is the time, followed by one column per variable.

```bash
isofParseSolverLog log.simpleFoam -o progress.csv
```

Several log files can be given; they are processed one after another. Without `-o`, the table is written to standard output.

## Renaming Patches: isofRenamePatches

`isofRenamePatches` renames patches in the boundary file of a mesh, and optionally changes their type.

```bash
isofRenamePatches inlet:inflow outlet:outflow:patch walls:hull:wall
isofRenamePatches -z -r oldName:newName      # also remove patches without faces
```

Each argument has the form `<old name>:<new name>[:<new type>]`.

| Option | Description |
|---|---|
| `-l`, `--case-dir DIR` | case directory (default: the current directory) |
| `-t`, `--time TIME` | directory containing the mesh (default `constant`) |
| `-z`, `--filterZero` | remove patches with zero faces |

## Converting VTK Data to Fields: isofVTKToField

`isofVTKToField` reads a cell data array from a legacy VTK file and writes it as an OpenFOAM list, i.e. the number of values followed by the values in parentheses. Prefixed with `nonuniform List<scalar>` (or `List<vector>`), it can be used as field data, e.g. in an `internalField` entry.

```bash
isofVTKToField result.vtk T -o T.list
```

The first argument is the VTK file, the second the name of the cell data array. Without `-o`, the list is written to standard output. If the array doesn't exist, the available arrays are listed.

## Helper Scripts

These scripts are installed together with InsightCAE, under the names given here.

### Used by Other Programs

These scripts are called by the workbench or by other InsightCAE programs. They also have to be available on remote hosts that are used for [remote execution](remote-execution.md).

| Script | Purpose |
|---|---|
| `isPVFindPort.sh` | finds a free network port (used by remote execution) |
| `isRemoteShell.sh` | opens a shell in the remote working directory of a case, as configured in `meta.foam` (the "Shell..." button of the workbench) |
| `isofWaitForWrite.sh [-p] [-c DIR]` | triggers an immediate write of the running solver (see [Triggering Output](openfoam-apps.md#triggering-output)) and waits until the new time directory exists; with `-p`, the time step is reconstructed afterwards (used by `isofExecutionManager`) |
| `isPV.py` | old ParaView launcher, still used by `isofCaseBuilder` and `isofExecutionManager`; use `isofPV` instead |
| `isPVRemote.sh` | old launcher for ParaView on a remote case; use `isofPVRemote` instead |

### isofRun.py

`isofRun.py` runs an OpenFOAM command (by default the solver of the case) serially or in parallel, depending on `system/decomposeParDict`. For a parallel run, it decomposes the case, runs the command with `mpirun` and reconstructs the result. The run scripts written by `isofCaseBuilder` use it.

```bash
isofRun.py                       # run the solver of the case
isofRun.py snappyHexMesh -overwrite
```

Options must be given before the command:

| Option | Description |
|---|---|
| `-c`, `--case DIR` | case directory (default: the current directory) |
| `-d`, `--no-decomp` | don't decompose (the case is already decomposed) |
| `-f`, `--field-decomp` | decompose only the fields |
| `-r`, `--no-reconst` | don't reconstruct |
| `-l`, `--reconst-only-latesttime` | reconstruct only the latest time step |
| `-m`, `--mesh-reconst` | reconstruct the mesh (`reconstructParMesh`) |
| `--remove-processordirs` | delete the processor directories after reconstruction |
| `-i`, `--mirun-cmd CMD` | MPI launcher (default `mpirun`) |

### Stand-alone Scripts

| Script | Purpose |
|---|---|
| `isSanitizeFileNames.py [-k] [-r] [-f] FILES` | copies files to names without spaces, brackets and umlauts, in lower case (`-k` keeps the case, `-r` renames instead of copying, `-f` overwrites existing files) |
| `isRelinkSubcaseMeshes.py DIRS` | replaces the mesh files in `<dir>/constant/polyMesh` of sub-cases by symbolic links to the mesh of the parent case (`../../../constant/polyMesh`) |
