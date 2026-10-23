import os
import shutil

from dash import _dash_renderer

react_version = os.environ.setdefault("REACT_VERSION", "19.2.4")

if react_version in _dash_renderer._available_react_versions:
    # Pytest's Dash plugin may import the renderer before this module sets the environment.
    _dash_renderer._set_react_version(react_version)
elif react_version == "19.2.4":
    react_base = "https://unpkg.com/umd-react@19.2.4/dist"
    shim_url = (
        "https://cdn.jsdelivr.net/gh/plotly/dash@0548848db7cda6ca3e44045183c374423a52864d/dash/dash-renderer/src/react-shim.js"
    )
    _dash_renderer._js_dist_dependencies[:] = [
        {
            "external_url": {
                "prod": [
                    "https://unpkg.com/@babel/polyfill@7.12.1/dist/polyfill.min.js",
                    f"{react_base}/react.production.min.js",
                    f"{react_base}/react-dom.production.min.js",
                    shim_url,
                    "https://unpkg.com/prop-types@15.8.1/prop-types.min.js",
                ],
                "dev": [
                    "https://unpkg.com/@babel/polyfill@7.12.1/dist/polyfill.min.js",
                    f"{react_base}/react.development.js",
                    f"{react_base}/react-dom.development.js",
                    shim_url,
                    "https://unpkg.com/prop-types@15.8.1/prop-types.js",
                ],
            },
            "external_only": True,
            "namespace": "dash",
        }
    ]

chrome = shutil.which("google-chrome") or shutil.which("chromium-browser")
if chrome:
    os.environ.setdefault("DASH_TEST_CHROMEPATH", chrome)
