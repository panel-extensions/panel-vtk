import os
import shutil
import subprocess
import sys
import zipfile
from io import StringIO
from pathlib import Path
from unittest.mock import Mock

import pytest
from bokeh.resources import CDN, INLINE
from panel.config import config
from panel.io import resources

from panel_vtk import VTKJS, VTKVolume
from panel_vtk._bundle import Assets
from panel_vtk.panes import DIST_PATH, AbstractVTK


@pytest.fixture(params=["1.2.3", "1.2.4.dev1+g123456"])
def assets(request, monkeypatch):
    # Restore the original CDN registration even on an untagged checkout.
    monkeypatch.setitem(resources.EXTENSION_CDN, DIST_PATH, "")
    del resources.EXTENSION_CDN[DIST_PATH]
    assets = Assets("panel-vtk", DIST_PATH, request.param)
    monkeypatch.setattr(AbstractVTK, "_assets", assets)
    assert (DIST_PATH in resources.EXTENSION_CDN) == (request.param == "1.2.3")
    with config.set(inline=False, notebook_resources="cdn"):
        yield assets


@pytest.mark.parametrize("mode", ["notebook", "inline", "jupyter", "server"])
def test_bundle_location(assets, mode, monkeypatch, document):
    monkeypatch.setattr(resources, "NOTEBOOK_RESOURCES", mode != "server")
    if mode == "server":
        document._session_context = Mock()
    with config.set(inline=mode == "inline", notebook_resources="jupyter" if mode == "jupyter" else "cdn"):
        props = VTKJS()._get_properties(document)

    if mode in ("jupyter", "server"):
        prefix = "/panel-preview/" if mode == "jupyter" else "./"
        assert props["esm"].startswith(f"{prefix}static/extensions/panel-vtk/panel-vtk.bundle.js?")
    elif mode == "notebook" and assets.version == "1.2.3":
        assert props["esm"] == "https://cdn.holoviz.org/panel-vtk/v1.2.3/panel-vtk.bundle.js"
        assert props["importmap"] == {}
    else:
        assert props["bundle"] != "url"
        assert props["esm"] == assets.bundle.read_text(encoding="utf-8")
        return
    assert props["bundle"] == "url"


@pytest.mark.parametrize("resource", [CDN, INLINE], ids=["cdn", "inline"])
def test_save_bundle(assets, resource):
    html = StringIO()
    VTKVolume().save(html, resources=resource)
    use_cdn = resource is CDN and assets.version == "1.2.3"
    assert ("https://cdn.holoviz.org/panel-vtk/v1.2.3/panel-vtk.bundle.js" in html.getvalue()) == use_cdn
    assert ("vtkOpenGLRenderWindow" in html.getvalue()) != use_cdn


@pytest.mark.wheel
@pytest.mark.timeout(260)
@pytest.mark.skipif(not all(map(shutil.which, ["node", "npm", "esbuild"])), reason="Needs JS build tools")
def test_vendored_wheel(tmp_path):
    """The vendored copy must not use a separately installed panel-vtk's version or bundle."""
    for module in ("build", "hatchling", "hatch_vcs"):
        pytest.importorskip(module)
    root = Path(__file__).parents[1]
    project = tmp_path / "project"
    shutil.copytree(root / "src", project / "src", ignore=shutil.ignore_patterns("dist", "_version.py", "__pycache__"))
    for filename in ("pyproject.toml", "hatch_build.py", "README.md", "LICENSE.txt"):
        shutil.copy(root / filename, project)
    subprocess.run(
        [sys.executable, "-m", "build", "--wheel", "--no-isolation"], cwd=project, check=True,
        env=dict(os.environ, SETUPTOOLS_SCM_PRETEND_VERSION="3.2.1"), timeout=180,
    )
    vendor = tmp_path / "hostpkg" / "_vendor"
    with zipfile.ZipFile(project / "dist" / "panel_vtk-3.2.1-py3-none-any.whl") as wheel:
        for name in wheel.namelist():
            if name.startswith("panel_vtk/"):
                wheel.extract(name, vendor)

    subprocess.run([sys.executable, "-c", """
from pathlib import Path

from panel.io.server import get_server
from tornado.httpclient import AsyncHTTPClient

from hostpkg._vendor.panel_vtk import VTKVolume, __version__

assert __version__ == '3.2.1'
bundle = Path('hostpkg/_vendor/panel_vtk/dist/panel-vtk.bundle.js').resolve()
assert VTKVolume._bundle_path == bundle
assert VTKVolume()._get_properties(None)['esm'] == 'https://cdn.holoviz.org/panel-vtk/v3.2.1/panel-vtk.bundle.js'
path = VTKVolume._render_esm(server=True)
assert path.startswith('./static/extensions/panel-vtk/panel-vtk.bundle.js?')
server = get_server(VTKVolume(), port=0, show=False, verbose=False)
server.start()
try:
    url = f'http://127.0.0.1:{server.port}/{path[2:]}'
    response = server.io_loop.run_sync(lambda: AsyncHTTPClient().fetch(url), timeout=10)
    assert response.body == bundle.read_bytes()
finally:
    server.stop()
"""], cwd=tmp_path, check=True, timeout=60)
