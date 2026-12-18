# Creating and Distributing Snapshots of a Build

## Linux Build

### Creation

Move into the build directory and execute CPack, e.g.:

```bash
$ cd ~/Projekte/build-insight-Desktop_superbuild-Debug
$ cpack -G TGZ
```

### Installation

The resulting archive has to be copied to the target and unpacked. For example:

```bash
$ tar xzf insightcae_5.0.139-gf41a2d2c~ubuntu24.04_amd64.tar.gz
```

Then change the path to the environment setup script in $HOME/.bashrc:

```bash
source <UNPACK PATH>/insightcae_5.0.139-gf41a2d2c~ubuntu24.04_amd64/usr/local/bin/insight_setenv.sh
```

(Replace \<UNPACK PATH\> with the path, in which the tar xzf command was executed. Also the version number in the archive will be different)

A new shell needs to be opened to apply the changes.

## Windows Build using MXE

### Creation

There is a script for creating the MSI installer which also copied the required dependencies from the MXE installation. It is intended to be executed from the build directory. For example:

```bash
cd ~/Projekte/build-insight-Desktop_MXE32_shared-Release
../insight/generateInsightCAEWindowsMSI.py  -s ../insight -v 5.0.139
```

(The correct version number should be inserted after "-v")

This will yield an installation package "insightcae.msi".

### Installation

The resulting MSI package has to be copied to the target and installed using the Windows tools (double click in the explorer window on the file).
