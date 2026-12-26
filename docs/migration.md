# Migrating from Panel

To use the standalone VTK panes, install `panel-vtk` with Python 3.12+ and Panel 1.11+.

## Imports

Replace `pn.pane.VTK` and `pn.pane.VTKVolume` (or `pn.ui.VTK` and `pn.ui.VTKVolume`) with imports from `panel_vtk`:

```python
from panel_vtk import VTK, VTKVolume
```

The specific pane classes are also available: `VTKRenderWindowSynchronized`, `VTKRenderWindow`, `VTKJS` and `VTKVolume`. `VTK` picks the right one for the object it is given, as before.

If your Panel version already includes VTK, import from `panel_vtk` to select the standalone implementation.

## Extension

Direct imports load vtk.js on demand, so `pn.extension()` is enough in a notebook. The package also registers `vtk` as a `panel.extensions` entry point for versions of Panel that discover extensions by name.

## Scene paths and URLs

The browser fetches remote `.vtkjs` scenes. Python reads local files and streams, and `export_vtkjs()` downloads remote scenes in Python. Use trusted sources. Panel 1.12 excludes `VTKJS.object` from URL synchronization because it can name a local file.

## JavaScript callbacks

The panes are now built on Panel's `JSComponent`, which stores parameter values on the model's `data`. Callbacks that set or read a VTK pane parameter need `.data`:

```python
# Before
toggle.jslink(vtk_pane, code={"value": "target.orientation_widget = source.value"})

# After
toggle.jslink(vtk_pane, code={"value": "target.data.orientation_widget = source.value"})
```

`jslink` with a parameter mapping such as `widget.jslink(vtk_pane, value="orientation_widget")` works unchanged.

The vtk.js objects that callbacks used are still available on the model:

- `target.renderer_el`: the vtk.js full screen render window, e.g. `target.renderer_el.getRenderWindow().render()`
- `target.getActors(ref)`: the actors of the scene, optionally filtered by the reference of a Python VTK object
- `target.outline` and `target.outline_actor` on synchronized render windows, to highlight the bounds of an actor
