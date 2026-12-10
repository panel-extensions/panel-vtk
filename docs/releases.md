# Release Notes

## Version 0.1.0

The first release of `panel-vtk`, which takes over the VTK support that used to ship with Panel as `pn.pane.VTK` and `pn.pane.VTKVolume`.

The panes keep their parameters and behavior. The frontend is now an ESM bundle built on vtk.js 30, loaded on demand instead of through `pn.extension("vtk")`. See [Migrating from Panel](migration.md) for the changes that affect JavaScript callbacks.
