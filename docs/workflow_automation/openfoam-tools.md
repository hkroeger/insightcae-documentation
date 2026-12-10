# OpenFOAM Support Tools

InsightCAE comes with a few tools that help with OpenFOAM cases, whether they were created by a simulation app or not. Each tool prints its full list of options with `--help`.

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
