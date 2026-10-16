"""Read clientside demo code from the single documentation JavaScript asset."""

import re

from ..config import ASSETS_PATH

BUNDLE_PATH = ASSETS_PATH / "js" / "bundle.js"


def bundled_clientside_script(name: str) -> str:
    source = BUNDLE_PATH.read_text(encoding="utf-8")
    marker = rf"(?ms)^// {re.escape(name)}\n(?P<script>\(function \(\) \{{\n.*?^\}}\)\(\);)"
    match = re.search(marker, source)
    if match is None:
        raise ValueError(f"Clientside script {name!r} is missing from {BUNDLE_PATH}")
    return match.group("script")
