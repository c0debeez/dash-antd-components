import os
import shutil

from dash import _dash_renderer

react_version = os.environ.setdefault("REACT_VERSION", "18.3.1")
os.environ.setdefault("DASH_DISABLE_VERSION_CHECK", "true")

# Pytest's Dash plugin may import the renderer before this module sets the environment.
_dash_renderer._set_react_version(react_version)

chrome = shutil.which("google-chrome") or shutil.which("chromium-browser")
if chrome:
    os.environ.setdefault("DASH_TEST_CHROMEPATH", chrome)
