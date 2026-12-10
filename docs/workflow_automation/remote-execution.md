# Remote Execution

Instead of running locally, an analysis can run on another computer: a Linux server reachable via SSH, or a WSL (Windows Subsystem for Linux) distribution on the local Windows computer. The [workbench](workbench.md) remains the front end: parameters are edited locally, and progress, log messages and results are displayed as in a local run.

## How a Remote Run Works

On the remote host, the console program [`analyze`](analyze.md) is started in server mode (`analyze --server --port <port>`). The workbench talks to it through a small HTTP interface. A remote run goes through these steps:

1. **Set up the remote workspace:** the remote working directory is created if it does not exist (or a temporary one is created), and a free network port is determined on the remote host.
2. **Upload the input file:** the current parameter set is written as `param.ist` into the remote working directory. External files should be embedded into the parameter set (see [Saving Parameters](workbench.md#saving-parameters)), so that they are available on the remote side.
3. **Launch the remote analysis server:** `analyze` is started in the background on the remote host. Its output goes to `analyze.log` in the remote working directory.
4. **Establish contact:** the port of the remote server is made accessible on the local computer (through an SSH tunnel for SSH hosts; WSL ports are reachable directly), and the workbench waits until the server answers.
5. **Monitor:** the workbench polls progress and log messages and displays them in the Execution tab.
6. **Fetch the results:** when the analysis has finished, the result set is transferred and loaded into the Output tab. Then the remote server is stopped.
7. **Download (optional):** if "Download when finished" is checked, the remote working directory is copied into the local working directory with `rsync`.
8. **Clean up:** a temporary remote working directory is removed.

If any step fails, the steps done so far are rolled back: the remote server process is terminated together with all its child processes (e.g. solvers), and a temporary remote directory is removed. The error message gives the reason and, if the remote server failed, the last lines of its log file `analyze.log`.

## Configuring Remote Hosts

The available remote hosts are defined in files named `remoteservers.list`. They are read from the InsightCAE share directories:

- the user-specific directory `~/.insight/share` (on Windows `%USERPROFILE%\.insight\share`, or the directory given in the environment variable `INSIGHT_USERSHAREDDIR`),
- the global directories (`/usr/share/insight` or the directories listed in the environment variable `INSIGHT_GLOBALSHAREDDIRS`).

All files are combined. If the same label is defined in both a user-specific and a global file, the user-specific definition is used. The list can be edited in the workbench under *Settings → Remote servers...*, where a host can also be marked as preferred.

Example file:

```xml
<root>
  <!-- Linux server, reachable via passwordless SSH -->
  <remoteServer label="cluster1" type="SSHLinux"
                host="cluster1.example.com" baseDirectory="/scratch/myuser" np="32"/>

  <!-- WSL distribution on the local Windows computer -->
  <remoteServer label="wsl" type="WSLLinux"
                distributionLabel="Ubuntu-22.04" baseDirectory="/home/myuser/runs"/>

  <preferredServer label="cluster1"/>
</root>
```

### Basic Attributes

| Attribute | Description |
|---|---|
| `label` | name under which the host appears in the workbench |
| `type` | `SSHLinux` or `WSLLinux` |
| `host` | (SSH only) host name as passed to `ssh`; aliases from `~/.ssh/config` can be used |
| `distributionLabel` | (WSL only) name of the WSL distribution, as listed by `wsl --list` |
| `baseDirectory` | directory on the remote host below which temporary working directories are created |
| `np` | (optional, default 1) number of processors available on the host |

### Hosts Launched on Demand

For hosts that are started only when needed (e.g. virtual machines or cloud instances), commands can be given that are executed **locally**:

| Attribute | Executed when |
|---|---|
| `launchCommand` | the host is needed but not reachable. Afterwards, the workbench waits up to `launchTimeout` seconds (default 300) for the host to become reachable. If it doesn't, `shutdownCommand` is executed and the run fails with an error. |
| `shutdownCommand` | the host is no longer needed |
| `existenceCheckCommand` | it must be checked whether a cloud instance exists: exit code 0 means it exists, anything else means it does not |
| `creationCommand` | the host is needed, is not reachable and does not exist. The workbench then waits up to `launchTimeout`. If the host is still unreachable, `launchCommand` is executed (if given) and the workbench waits again. If the host is still not reachable, the created instance is disposed of. |
| `destructionCommand` | the instance is to be deleted. For a running host, `shutdownCommand` is executed first (if given). |

`existenceCheckCommand`, `creationCommand` and `destructionCommand` must be given together or not at all.

In all five commands, the placeholders `%{serverLabel}` and `%{host}` are replaced by the label and the host name of the server before execution.

A group of identical hosts can be defined with a `remoteServerPool` element, which has the additional attributes `maxSize` and `np`. The placeholder `%d` in `host`, `launchCommand` and `shutdownCommand` is then replaced by the instance number.

!!! note "Renamed attributes"
    In earlier versions, `launchCommand`, `shutdownCommand` and `launchTimeout` were called `creationCommand`, `destructionCommand` and `creationTimeout`. These names now have a different meaning (see above), so existing server lists have to be adapted.

All commands can also be entered in the server configuration dialog (*Settings → Remote servers...*). There, servers can also be launched (including creating their instance), shut down and disposed of ("Shutdown & Dispose").

### Requirements on the Remote Host

- The same version of InsightCAE is installed, and `analyze` is found in the `PATH` of a non-interactive login shell (`bash -lc`). This also applies to the helper script `isPVFindPort.sh` and to `rsync`.
- SSH hosts: login via SSH without a password (e.g. with public-key authentication). `ssh` and `rsync` must be available on the local computer.
- WSL: the distribution is installed, and InsightCAE is installed inside it (the InsightCAE WSL setup wizard can be used for this).

## Selecting Remote Execution for an Analysis

The execution location is set in the analysis form by clicking "Setup..." in the "Execution" area. In the "Setup Workspace" dialog:

- Select the local working directory, or leave it as a temporary directory. For remote runs, a local directory is created automatically if none is selected, but it is not removed afterwards.
- Check "Execute on remote host" and select the host from the configured list.
- Optionally, select the remote working directory with "...". If it is left at "(auto create)", a temporary directory is created below the `baseDirectory` of the host and removed after the run.

If an analysis cannot run on the local operating system (e.g. an OpenFOAM-based analysis on Windows), remote execution is preselected and cannot be turned off.

The selected remote location is stored in the file `meta.foam` in the local working directory. When the analysis is opened again from this directory, the remote location is restored.

## Controls During and After a Remote Run

Once remote execution is configured, the analysis form shows the host and the remote directory ("Run on remote host ... in ...") and offers these buttons:

| Button | Action |
|---|---|
| Run | starts the remote run as described above |
| Kill | cancels the run: the remote analysis is interrupted, the remote server is stopped and a temporary remote directory is removed |
| Disconnect | detaches the workbench from a running remote analysis without stopping it. The analysis continues on the remote host, and the workbench may even be closed. |
| Resume | reconnects to a disconnected remote analysis and continues monitoring it, also after reopening the analysis from its working directory |
| Download when finished | if checked, the remote working directory is copied to the local working directory after the run |
| Remove remote directory | if checked, the remote working directory is deleted after the run |
| Shutdown after completion | if checked, the remote host is shut down after the run |
| Dispose host | if checked, the host instance is disposed of (destroyed) after the run |
| Upload to remote location / Download from remote location | copies the contents of the working directory between the local and the remote side manually |
| Remove remote | deletes the remote working directory with its contents (only while no remote run is active) |

For OpenFOAM-based analyses, the buttons for triggering immediate output, cleaning the case, opening a shell and launching ParaView also act on the remote working directory. ParaView is then started as a client–server pair (see [Launching ParaView](openfoam-apps.md#launching-paraview)).

The command line tool [`isofExecutionManager`](openfoam-tools.md#execution-monitor-isofexecutionmanager) works with the same `meta.foam` configuration and can be used to sync, monitor or clean up remote cases outside the workbench.

## Troubleshooting

*"The remote analysis server has exited during its startup"* or *"... has exited unexpectedly"*
:   The message contains the last lines of `analyze.log` from the remote working directory, including the exit code of `analyze`. Common reasons: `analyze` is not in the `PATH` of the remote login shell ("command not found", exit code 127), or a different InsightCAE version is installed on the remote host (unknown parameters in the input file).

*"The log file ... does not exist"*
:   The server process was not started at all. Check whether the remote working directory is writable and whether the remote host is reachable (`ssh <host> true` or `wsl -d <distribution> --exec bash -lc true`).

*"Could not contact analysis server after launching it"*
:   The server was started, but its port could not be reached, e.g. because of a broken SSH tunnel or a firewall.
