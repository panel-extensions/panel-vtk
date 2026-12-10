import DataAccessHelper from "@kitware/vtk.js/IO/Core/DataAccessHelper"
import vtkHttpSceneLoader from "@kitware/vtk.js/IO/Core/HttpSceneLoader"
import vtkFullScreenRenderWindow from "@kitware/vtk.js/Rendering/Misc/FullScreenRenderWindow"

import {VTKBaseView, macro} from "./vtk_base.js"

// HttpSceneLoader assigns to the Node.js `global`, which the vtk.js UMD
// build polyfills but an ESM bundle does not.
globalThis.global ??= globalThis

class VTKJSView extends VTKBaseView {
  connect_signals() {
    super.connect_signals()
    this.model.on(["_data", "_data_url"], () => this.rebuild())
  }

  build() {
    super.build()
    this._create_orientation_widget()
    this._set_axes()
  }

  init_vtk_renwin() {
    this._vtk_renwin = vtkFullScreenRenderWindow.newInstance({
      rootContainer: this._vtk_container,
      container: this._vtk_container,
    })
  }

  plot() {
    const {_data: data, _data_url: data_url} = this.model
    if (data == null && data_url == null) {
      this._vtk_renwin.getRenderWindow().render()
      return
    }
    const renwin = this._vtk_renwin
    let bytes_promise
    if (data_url) {
      bytes_promise = DataAccessHelper.get("http").fetchBinary(data_url)
    } else {
      bytes_promise = Promise.resolve(data)
    }
    bytes_promise.then((zipContent) => {
      if (renwin !== this._vtk_renwin) {
        return
      }
      const dataAccessHelper = DataAccessHelper.get("zip", {
        zipContent,
        callback: () => {
          const sceneImporter = vtkHttpSceneLoader.newInstance({
            renderer: renwin.getRenderer(),
            dataAccessHelper,
          })
          const on_ready = macro.debounce(() => {
            setTimeout(() => {
              if (renwin !== this._vtk_renwin) {
                return
              }
              if (this._axes == null && this.model.axes) {
                this._set_axes()
              }
              this._set_camera_state()
              this._get_camera_state()
              this._vtk_render()
            }, 100)
          }, 100)
          sceneImporter.setUrl("index.json")
          sceneImporter.onReady(on_ready)
        },
      })
    })
  }
}

export function render(props) {
  new VTKJSView(props).render()
}
