# Console Execution: analyze

The program `analyze` runs an analysis without the graphical user interface, in batch mode. This is useful on headless computers and for integrating InsightCAE into workflows with third-party software. The input file can be saved from the [workbench](workbench.md#saving-parameters), written by a script or created in any text editor.

```bash
analyze inputfile.ist
```

By default, the current directory is the working directory. When the analysis has finished, the result set is saved there as `<inputfile>.isr` and rendered into the PDF report `<inputfile>.pdf`.

`analyze --help` lists all options. They are described below.

## General Options

| Option | Description |
|---|---|
| `-w`, `--workdir DIR` | execution directory (must exist); default: the current directory |
| `-n`, `--new TYPE` | run an analysis of the given type with its default parameters, without an input file |
| `-c`, `--savecfg FILE` | save the final parameter set, including all command line overrides, to `FILE` (relative to the working directory) |
| `-o`, `--output-file FILE` | write the results to `FILE` instead of the default `.isr` and `.pdf` files. The format follows from the extension: a PDF report or an ISR result set |
| `-x`, `--skiplatex` | don't run `pdflatex`; write the LaTeX source of the report (`<inputfile>.tex`) instead of the PDF |
| `--report-skip-input-parameters` | leave the input parameters out of the report |
| `--libs LIB` | load an additional library with analysis modules (can be repeated) |
| `-r`, `--version` | print the version and exit |

For example, to run the input file `case.ist` in the directory `run1` and keep a copy of the parameters that were actually used:

```bash
analyze -w run1 -c used.ist case.ist
```

## Querying the Installation

These options print information and exit without running anything:

| Option | Description |
|---|---|
| `--list-analyses` | list the available analysis types by category, with the library that provides each one |
| `--list-features TYPE` | list the switchable features (bool, selection, selectable subset, array parameters) and the other parameters of analysis `TYPE` |
| `--list-libraries` | list the add-on libraries that were found and loaded |
| `--list-ofes` | list the available OpenFOAM environments, marking the current and the preferred one |

```bash
analyze --list-features "Numerical Wind Tunnel"
```

## Changing Parameters

Parameter values from the input file can be overridden on the command line. Each option can be given any number of times:

| Option | Parameter type |
|---|---|
| `-b`, `--bool PATH:VALUE` | boolean |
| `-l`, `--selection PATH:VALUE` | selection |
| `-s`, `--string PATH:VALUE` | string |
| `-p`, `--path PATH:VALUE` | file path |
| `-d`, `--double PATH:VALUE` | double |
| `-v`, `--vector PATH:VALUE` | vector; components separated by spaces, commas or semicolons |
| `-i`, `--int PATH:VALUE` | integer |

`PATH` is the [parameter path](index.md#parameter-paths), and the value follows it, separated by a colon. Values cannot contain a colon themselves. If the value contains spaces, quote the whole argument:

```bash
analyze --path "run/mapFrom:/a/path/with spaces" inputfile.ist
analyze -d operation/v:12.5 -v "geometry/transformation/forwarddir:-1 0 0" inputfile.ist
```

Arrays can be modified as well:

| Option | Description |
|---|---|
| `--set-array-size PATH:N` | enlarge the array at `PATH` to `N` elements; new elements get default values |
| `--add-to-labeledarray PATH:LABEL` | add an element with the label `LABEL` and default values to the labelled array at `PATH` |

```bash
analyze --set-array-size mesh/refinementZones:2 -i mesh/refinementZones/1/lx:6 inputfile.ist
```

### Merging Other Parameter Files

`-m`, `--merge` reads the values of another parameter file into the current parameter set. This is applied before the individual overrides above, and can be repeated.

- `--merge other.ist` merges the whole file.
- `--merge other.ist:SOURCEPATH:TARGETPATH` reads the subsection `SOURCEPATH` from `other.ist` into the subsection `TARGETPATH` of the current parameter set.

```bash
analyze --merge common_mesh_settings.ist case.ist
```

## Server Mode

With `--server`, `analyze` starts a REST API server and keeps running after the analysis has finished, until the result set has been fetched via the API. This is how the workbench runs [remote analyses](remote-execution.md); it is usually not started by hand.

| Option | Description |
|---|---|
| `--server` | start the REST API server |
| `--listen ADDRESS` | server address (default `127.0.0.1`) |
| `--port PORT` | server port (default `8090`) |
