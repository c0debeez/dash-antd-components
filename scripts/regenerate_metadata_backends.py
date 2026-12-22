"""Let Dash generate Python bindings and validators from normalized TS metadata."""

import json
import sys
from pathlib import Path

from dash.development.component_generator import generate_components

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    # Fail loudly rather than silently dropping custom types in Dash's loader.
    dash_prop_typing = __import__("dash_prop_typing")
    dash_prop_typing.write_shared_types_module(Path("dash_antd_components"))
    generate_components(
        "./src/components",
        "dash_antd_components",
        package_info_filename="package-info.json",
        metadata=json.loads(Path("dash_antd_components/metadata.json").read_text(encoding="utf-8")),
        custom_typing_module="dash_prop_typing",
    )
