# Building InsightCAE from the Sources

The InsightCAE sources are prepared to be built in a Posix environment. The developers use Ubuntu Linux in the latest LTS version. The Windows version is cross-compiled using the MXE cross compiling suite.

## Building in Linux

Some prerequisites:

-   GCC 10 should be used. Newer version were found to have buggy optimizers.

-   For Ubuntu, there is a package containing all the important dependencies. Install it by

    ```bash
    $ sudo apt install insightcae-dependencies
    ```

### CMake Configuration and Building

An out-of-source build is recommended. If the aforementioned dependencies package is used, the following variables need to be added to the CMake configuration:

-   INSIGHT_SUPERBUILD=/opt/insightcae

Once configured, the project is built either by

```bash
$ make
```

or

```bash
$ ninja
```

depending on the chosen generator.

### Execution

Once built, the InsightCAE programs can be executed directly from the build folder, provided that the environment is set.

To setup the environment, add the appropriate script to the beginning of the  /.bashrc file:

```bash
source /path/to/build/directory/bin/insight_setenv.sh
```

## Building for Windows

The Windows version so far has only been created using a cross compiler.

### MXE Cross-Compiler

First, an installation of MXE is required. There is Ubuntu installation package in the InsightCAE development repository (see [Installation on Linux](../installation/linux.md)). It contains all the required dependencies plus some additional packages (i.e. dxflib and python 3.6) and a number of patches. It can be installed using:

```bash
$ sudo apt install mxe
```

On other Linux distributions, MXE probably needs to be built from its sources. The following command should do the build of all required packages:

```bash
$ make -j10 MXE_TARGETS=i686-w64-mingw32.shared MXE_PLUGIN_DIRS="plugins/gcc10 plugins/boost_1_66_0" pe-util cgal gettext gcc glew glfw3 mesa harfbuzz armadillo boost dxflib freetype libgcrypt glib gsl hdf5 libiconv libidn libidn2 vtk oce openssl jpeg qt5 cryptopp poppler libntlm openssl wt tiff libgsasl
```

### Setup QtCreator IDE

First, edit the "Kit" settings in QtCreator and create a Kit for MXE. Therefore, add:

1.  GCC compiler "GCC MXE32 shared", select /opt/mxe/usr/bin/i686-w64-mingw32.shared-gcc

2.  C++ compiler "GCC MXE32 shared", select /opt/mxe/usr/bin/i686-w64-mingw32.shared-g++

3.  Qt installation "Qt MXE32 shared", select /opt/mxe/usr/i686-w64-mingw32.shared/qt5/bin/ qmake

4.  In section "CMake", add "CMake MXE shared", select /opt/mxe/usr/bin/i686-w64-mingw32.shared-cmake

5.  Finally add a Kit "Desktop MXE32 shared" and select all the previously added entities

### Configure the Project for MXE

Some variables need to be added to the CMake configuration:

-   PYTHON_INCLUDE_DIRS=/opt/mxe/usr/i686-w64-mingw32.shared/python36/include

-   PYTHON_INCLUDE_DIR=/opt/mxe/usr/i686-w64-mingw32.shared/python36/include

-   PYTHON_LIBRARIES=/opt/mxe/usr/i686-w64-mingw32.shared/python36/python36.dll

-   PYTHON_LIBRARY=/opt/mxe/usr/i686-w64-mingw32.shared/python36/python36.dll

-   VTK_ONSCREEN_DIR=/opt/mxe/usr/i686-w64-mingw32.shared/lib/cmake/vtk-8.2

-   CMAKE_WRAPPER=/opt/mxe/usr/bin/i686-w64-mingw32.shared-cmake

-   INSIGHT_BUILD_MEDREADER:BOOL=OFF

With these variables manually added, it should be possible to build the project with QtCreator.

### Executing the Built Binaries in a Windows Machine

Install a SAMBA server and export the following paths as shares:

-   the build directory (e.g. build-insight-Desktop_MXE32_shared-Release) as share "insightwin"

Make sure to include the option `acl allow execute always = True` for the share. Otherwise there will be an error 0xc0000022 when it is attempted to execute an EXE file from the share.

Prepare a windows machine with the following steps:

-   install python3.6.8rc1.exe (32bit version is required!)

    Make sure to enable the option "add Python executable to PATH"!

-   map the share "insightwin" → drive I:

Set the following environment variables:

-   INSIGHT_GLOBALSHAREDDIRS=i:\\share\\insight

-   append to PATH:

    -   i:\\bin

    -   i:\\lib

Once this is done, it should be possible to execute the EXE files directly from the network drive I:\\bin

To run flow simulations or finite element analyses, the Windows installation needs a linux environment since the backend tools are mostly only available for Linux. Therefore, a WSL container is required with an InsightCAE linux version inside. For development purposes, it is beneficial to have the InsightCAE linux build from the same source available inside the WSL container as was used to create the Windows version. The following steps can be made to achieve this goal:

1.  Export the build folder (when QtCreator is used, it may be named like "build-insight-Desktop_superbuild-Debug") of the Linux build as an additional share by the Samba server (e.g. named "insightlin").

2.  Create an Ubuntu WSL container, e.g. execute in a Power Shell:

    ```bash
    > wsl.exe --install --distribution=Ubuntu-22.04
    ```

3.  Launch a shell in the newly created container:

    ```bash
    > wsl.exe
    ```

    and install the `insightcae-dependencies` package (compare [Installation on Linux](../installation/linux.md)).

    The following commands at the WSL containers bash prompt are required:

    ```bash
    $ sudo apt-key adv --fetch-keys http://downloads.silentdynamics.de/SD_REPOSITORIES_PUBLIC_KEY.gpg
    $ sudo add-apt-repository http://downloads.silentdynamics.de/ubuntu_dev
    $ sudo apt-get update
    $ sudo apt-get install insightcae-dependencies
    ```

    Then mount the share and add the environment setup script to the users' bashrc file:

    ```bash
    $ sudo mkdir -p /opt/build-insightcae
    $ echo '\\<server>\insightlin /opt/build-insightcae drvfs defaults 0 0' | sudo tee /etc/fstab
    $ sudo mount -a
    $ sed -i '1i source /opt/build-insightcae/bin/insight_setenv.sh' ~/.bashrc
    $ sed -i '1i source /opt/insightcae/bin/insight_setthirdpartyenv.sh' ~/.bashrc
    ```

Note: File I/O from within the WSL container is slowed down considerably by the Windows Defender Services. To improve performance, consider to disable this service and/or add exceptions where possible.
