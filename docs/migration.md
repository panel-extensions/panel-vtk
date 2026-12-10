# Migrating from Panel

Panel used to include the `VTK` and `VTKVolume` panes. They now live in `panel-vtk`, with the same parameters and behavior.

## Imports

Replace `pn.pane.VTK` and `pn.pane.VTKVolume` (or `pn.ui.VTK` and `pn.ui.VTKVolume`) with imports from `panel_vtk`:

```python
from panel_vtk import VTK, VTKVolume
```

The specific pane classes are also available: `VTKRenderWindowSynchronized`, `VTKRenderWindow`, `VTKJS` and `VTKVolume`. `VTK` picks the right one for the object it is given, as before.

Panel versions without built-in VTK support keep `pn.pane.VTK` and `pn.pane.VTKVolume` as deprecated aliases that resolve to `panel_vtk` when it is installed.

## Extension

`pn.extension("vtk")` is not required anymore. vtk.js is bundled with the panes and loaded the first time one is rendered. Declaring the extension still works and imports `panel_vtk`.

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
