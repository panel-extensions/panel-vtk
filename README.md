# ✨ panel-vtk

[![CI](https://img.shields.io/github/actions/workflow/status/panel-extensions/panel-vtk/test.yml?style=flat-square&branch=main)](https://github.com/panel-extensions/panel-vtk/actions/workflows/test.yml)
[![conda-forge](https://img.shields.io/conda/vn/conda-forge/panel-vtk?logoColor=white&logo=conda-forge&style=flat-square)](https://prefix.dev/channels/conda-forge/packages/panel-vtk)
[![pypi-version](https://img.shields.io/pypi/v/panel-vtk.svg?logo=pypi&logoColor=white&style=flat-square)](https://pypi.org/project/panel-vtk)
[![python-version](https://img.shields.io/pypi/pyversions/panel-vtk?logoColor=white&logo=python&style=flat-square)](https://pypi.org/project/panel-vtk)

Interactive 3D rendering of [VTK](https://vtk.org/) scenes, [PyVista](https://docs.pyvista.org/) plotters, `.vtkjs` files and volumetric data in [Panel](https://panel.holoviz.org/) apps and notebooks, powered by [vtk.js](https://kitware.github.io/vtk-js/).

Use `VTK` to render a scene and `VTKVolume` to explore a 3D array. You can import both directly from `panel_vtk`.

## Features

- Render a `vtkRenderWindow` or PyVista plotter and keep it in sync with Python by calling `synchronize()`
- Load `.vtkjs` scenes from a local file, a file-like object or an http(s) URL
- Render 3D NumPy arrays and `vtkImageData` as volumes with orthogonal slices and an interactive transfer function editor
- Axes, colorbars, corner annotations and an orientation widget
- Camera state synced back to Python, so panes can be linked or driven from widgets
- Export synchronized scenes to a file and load them again with `VTK.import_scene`

## Installation

Use Python 3.12 or later and Panel 1.11 or later:

```bash
pip install panel-vtk
```

To render VTK objects or PyVista plotters you also need `vtk` (and optionally `pyvista`):

```bash
pip install "panel-vtk[pyvista]"
```

You can render NumPy arrays and load `.vtkjs` files without installing `vtk` or `pyvista`.

Panel servers and the Panel Jupyter server extension serve vtk.js from the installed package. Other notebooks and HTML exports load the bundle from the HoloViz CDN for releases and embed it for development builds. To export a self-contained volume, use `volume.save("volume.html", resources="inline")`.

## Usage

### Render a PyVista plotter

```python
import panel as pn
import pyvista as pv

from panel_vtk import VTK

pn.extension()

plotter = pv.Plotter()
plotter.add_mesh(pv.Sphere(), color="tomato", smooth_shading=True)

scene = VTK(plotter.ren_win, width=500, height=500, orientation_widget=True)
scene.servable()
```

Changes made to the plotter after the pane is displayed are sent to the browser with `scene.synchronize()`. Interacting with the view updates `scene.camera`.

### Render a volume

```python
import numpy as np
import panel as pn

from panel_vtk import VTKVolume

pn.extension()

x, y, z = np.mgrid[-1:1:64j, -1:1:64j, -1:1:64j]
volume = VTKVolume(np.exp(-(x**2 + y**2 + z**2) * 4), display_slices=True, height=500, sizing_mode="stretch_width")
volume.servable()
```

### Load a `.vtkjs` file

```python
import panel as pn

from panel_vtk import VTK

pn.extension()

VTK("https://raw.githubusercontent.com/Kitware/vtk-js/master/Data/StanfordDragon.vtkjs", height=400, sizing_mode="stretch_width").servable()
```

Run any of these examples in a notebook or save one as `app.py` and run `panel serve app.py`. The browser fetches remote `.vtkjs` URLs even when the bundle is inline. For offline use, pass a local `.vtkjs` path or a binary stream to `VTKJS`.

The [reference notebooks](examples/reference) show how to configure the `VTK`, `VTKJS` and `VTKVolume` panes and the [gallery](examples/gallery) contains complete apps.

## Migrating from `pn.pane.VTK`

The panes have the same parameters and behavior as the ones in Panel, so most code only needs an import change:

```python
# Before
import panel as pn
pn.extension("vtk")
pn.pane.VTK(...), pn.pane.VTKVolume(...)

# After
from panel_vtk import VTK, VTKVolume
VTK(...), VTKVolume(...)
```

`pn.extension("vtk")` is optional when you import the panes directly. For JavaScript callbacks (`jslink`, `jscallback`, `js_on_click`) that target a VTK pane:

- Parameters such as `camera` or `orientation_widget` live on the model's `data`, i.e. `target.data.camera` instead of `target.camera`.
- `target.renderer_el` (the vtk.js render window) and `target.getActors()` are still available on the model.

## Development

The frontend lives in `src/panel_vtk/models` and is bundled together with vtk.js using Panel’s compiler. With [pixi](https://pixi.sh):

```bash
pixi run postinstall  # editable install
pixi run compile      # build src/panel_vtk/dist/panel-vtk.bundle.js
pixi run test         # unit tests
pixi run -e test-examples test-examples  # gallery and reference notebooks
pixi run -e test-ui test-ui  # Playwright UI tests
```

Use `pixi run compile-dev` to rebuild the bundle whenever the JavaScript changes.

## License

`panel-vtk` is released under the BSD 3-Clause license. vtk.js is distributed by Kitware under the BSD 3-Clause license.
