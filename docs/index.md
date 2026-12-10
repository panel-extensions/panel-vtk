# panel-vtk

Interactive 3D rendering of [VTK](https://vtk.org/) scenes, [PyVista](https://docs.pyvista.org/) plotters, `.vtkjs` files and volumetric data in [Panel](https://panel.holoviz.org/) apps and notebooks, powered by [vtk.js](https://kitware.github.io/vtk-js/).

`panel-vtk` is the new home of the `VTK` and `VTKVolume` panes that used to ship with Panel itself.

## Features

- Render a `vtkRenderWindow` or PyVista plotter and keep it in sync with Python by calling `synchronize()`
- Load `.vtkjs` scenes from a local file, a file-like object or an http(s) URL
- Render 3D NumPy arrays and `vtkImageData` as volumes with orthogonal slices and an interactive transfer function editor
- Axes, colorbars, corner annotations and an orientation widget
- Camera state synced back to Python, so panes can be linked or driven from widgets
- Export synchronized scenes to a file and load them again with `VTK.import_scene`

## Installation

Install it via `pip`:

```bash
pip install panel-vtk
```

To render VTK objects or PyVista plotters you also need `vtk` (and optionally `pyvista`):

```bash
pip install "panel-vtk[pyvista]"
```

`VTKVolume` renders NumPy arrays without `vtk`, and `.vtkjs` files need neither.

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
from panel_vtk import VTK

VTK("https://raw.githubusercontent.com/Kitware/vtk-js/master/Data/StanfordDragon.vtkjs", height=400, sizing_mode="stretch_width")
```

Put the code in a file `app.py` and serve it with `panel serve app.py`, or run it in a notebook.

The [reference notebooks](https://github.com/panel-extensions/panel-vtk/tree/main/examples/reference) document every parameter of the `VTK`, `VTKJS` and `VTKVolume` panes and the [gallery](https://github.com/panel-extensions/panel-vtk/tree/main/examples/gallery) contains complete apps.
Code written against `pn.pane.VTK` mostly needs an import change, see [Migrating from Panel](migration.md).
