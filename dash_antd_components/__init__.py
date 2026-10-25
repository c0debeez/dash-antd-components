from __future__ import print_function as _

import json
import os as _os
import sys as _sys

import dash as _dash
from dash import _dash_renderer

_react_version = _os.environ.get("REACT_VERSION", "19.2.4")
if not _react_version.startswith("19."):
    raise RuntimeError("dash-ant-design requires React 19. Set REACT_VERSION=19.2.4 or unset REACT_VERSION.")
_dash_renderer._set_react_version(_react_version)

from ._imports_ import *
from ._imports_ import __all__

if not hasattr(_dash, "__plotly_dash") and not hasattr(_dash, "development"):
    print(
        'Dash was not successfully imported. Make sure you don\'t have a file named \n"dash.py" in your current directory.',
        file=_sys.stderr,
    )
    _sys.exit(1)

_basepath = _os.path.dirname(__file__)
_filepath = _os.path.abspath(_os.path.join(_basepath, "package-info.json"))
with open(_filepath) as f:
    package = json.load(f)

npm_package_name = package["name"]
package_name = __name__
__version__ = package["version"]
async_chunks = sorted(
    filename[:-3]
    for filename in _os.listdir(_basepath)
    if filename.startswith("async-") and filename.endswith(".js")
)
chunks = [__name__, *async_chunks]

_js_dist = [
    {
        "relative_package_path": f"{chunk}.js",
        "external_url": f"https://unpkg.com/{npm_package_name}@{__version__}/{__name__}/{chunk}.js",
        "namespace": package_name,
        "async": "lazy" if chunk != __name__ else False,
    }
    for chunk in chunks
]

_js_dist.append(
    {
        "dev_package_path": "proptypes.js",
        "dev_only": True,
        "namespace": package_name,
    }
)

_css_dist = []

for _component in __all__:
    setattr(locals()[_component], "_js_dist", _js_dist)
    setattr(locals()[_component], "_css_dist", _css_dist)
