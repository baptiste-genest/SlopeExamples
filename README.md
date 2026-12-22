# Slope examples

Examples for [slope](https://github.com/baptiste-genest/slope), a library for
animated 3D slides, in C++ or Python. Each directory is one example, with its
code, its `deck.yaml` manifest and its files.

The examples go from the easiest to the hardest.

| Example | What it shows |
| --- | --- |
| [`hello`](hello) | slides written entirely in `deck.yaml`, with steps, labels, a box, an arrow and a stack |
| [`orbit`](orbit) | a moving 3D scene built from Lua snippets, with an orbit that you can tune and a label that follows the moon |
| [`shaders`](shaders) | three fragment shaders, with uniforms declared in the manifest, a 2D distance field, and a 3D one traced along the rays of polyscope |
| [`ripple`](ripple) | the smallest example with C++ code, with a mesh, an updater that uses a Lua snippet for the wave, and the two ways to show a scalar field |
| [`spheres`](spheres) | a whole scene in one fragment shader, animated by the keyframes of the deck, with values that you can change during the talk |
| [`arap`](arap) | as-rigid-as-possible deformation, with an Eigen solver, the slides that explain it, and a handle that you can drag during the talk |
| [`ripple_python`](ripple_python) | `ripple` written in Python |
| [`arap_python`](arap_python) | `arap` written in Python, with a solver that uses numpy and scipy |

In the first three examples, `main.cpp` only starts the presentation. `ripple`
is the first example with C++ code, about fifty lines. Read them in order.

## Building

Slope needs `pdflatex`, the `convert` program of ImageMagick, and `ffmpeg` for
videos. On Debian or Ubuntu, install them with this command.

```
sudo apt-get update
sudo apt-get install -y build-essential cmake git xorg-dev libglu1-mesa-dev libgl1-mesa-dev libegl-dev libgl1-mesa-dri imagemagick texlive-latex-base texlive-latex-extra texlive-latex-recommended texlive-fonts-recommended ffmpeg
```

ImageMagick must have the permission to convert pdf to png. If `convert`
refuses, see [the docs](https://slopedoc.github.io/cmake/).

CMake downloads slope, and slope downloads polyscope, eigen, spdlog, fmt,
yaml-cpp and luajit. So the first configuration takes some time.

```
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j$(nproc)
```

## Running

Give slope the folder of the project with `--project_path`.

```
./build/spheres/spheres --project_path spheres
```

`./run.sh spheres` builds the example first, then runs this command. When
`--project_path` gives the folder of the sources, slope reads `deck.yaml`, the
shaders and the snippets from the repository. So when you edit one of them, the
presentation changes on the next frame, and the Tuner saves its values in the
repository.

The Python examples do not need a build.

```
pip install "slope-slides>=0.3.1" scipy
python ripple_python/talk.py
```

`--export` draws every step and writes a pdf next to the deck, instead of
starting the presentation. `--resolution 1600x900` sets the size of the window.
All the options are in [the docs](https://slopedoc.github.io/options/).

## Adding an example

Create a directory next to the others, and add this line to the
`CMakeLists.txt` at the root.

```cmake
add_subdirectory(my_example)
```

Then write a `CMakeLists.txt` in the new directory.

```cmake
slope_example(my_example)
```

This builds the `.cpp` and `.h` files of the directory. It also lists
`deck.yaml`, the `.lua` snippets and the `.frag` shaders as sources, so the IDE
shows them next to the code. These files are not copied next to the executable.
The example reads them from its own directory, given by `--project_path`.
