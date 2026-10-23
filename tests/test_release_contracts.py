"""Public API and distribution contracts required for a release."""

from __future__ import annotations

import json
import re
from pathlib import Path

import dash_antd_components as dac
from dash_antd_components import _imports_

ROOT = Path(__file__).parents[1]
PACKAGE = ROOT / "dash_antd_components"


def component_metadata():
    metadata = json.loads((PACKAGE / "metadata.json").read_text(encoding="utf-8"))
    return {component["displayName"]: component for component in metadata.values()}


def typescript_exports():
    source = (ROOT / "src" / "index.ts").read_text(encoding="utf-8")
    block = re.search(r"export \{(.*?)\};", source, re.DOTALL)
    assert block is not None
    return {line.strip().removesuffix(",") for line in block.group(1).splitlines() if line.strip()}


def test_public_component_inventory_is_synchronized():
    metadata = component_metadata()
    exports = typescript_exports()

    assert len(dac.__all__) == 145
    assert len(dac.__all__) == len(set(dac.__all__))
    assert set(dac.__all__) == set(_imports_.__all__) == set(metadata) == exports
    assert {"Chart", "Sheet", "AudioPlayer", "VideoPlayer", "PDFViewer"} <= exports
    assert {"AlertErrorBoundary", "G2", "S2", "ThemeToken", "LunarCalendar"}.isdisjoint(exports)


def test_semantic_dom_registry_is_not_packaged():
    assert not (PACKAGE / "semantic-dom.json").exists()
    generated = ROOT / "build" / "semantic-dom.json"
    docs_resource = ROOT / "docs" / "src" / "resources" / "generated" / "semantic-dom.json"
    assert json.loads(generated.read_text(encoding="utf-8")) == json.loads(docs_resource.read_text(encoding="utf-8"))


def test_public_component_constructors_match_required_metadata():
    metadata = component_metadata()

    for name in dac.__all__:
        required = [
            prop_name
            for prop_name, prop in metadata[name].get("props", {}).items()
            if prop.get("required") and prop_name != "setProps"
        ]
        component = getattr(dac, name)

        if required:
            try:
                component()
            except TypeError as error:
                message = str(error)
                assert "Required argument" in message, name
                assert any(prop_name in message for prop_name in required), name
            else:
                raise AssertionError(f"{name} did not enforce required prop {required[0]}")
            continue

        descriptor = component().to_plotly_json()
        assert descriptor["namespace"] == "dash_antd_components", name
        assert descriptor["type"] == name


def test_public_props_are_documented():
    missing = [
        (component_name, prop_name)
        for component_name, component in component_metadata().items()
        for prop_name, prop in component.get("props", {}).items()
        if prop_name != "key" and not prop.get("description", "").strip()
    ]
    assert missing == []


def test_generated_async_resources_match_packaged_chunks():
    packaged = {path.name for path in PACKAGE.glob("async-*.js")}
    registered = {resource["relative_package_path"] for resource in dac._js_dist if resource.get("async") == "lazy"}

    assert packaged == registered
    assert "async-other.js" not in packaged
    assert {
        "async-chart.js",
        "async-chart-ava.js",
        "async-sheet.js",
        "async-viz-shared.js",
        "async-viz-canvas-shared.js",
        "async-dnd-shared.js",
        "async-media-shared.js",
        "async-pdf-viewer.js",
        "async-pdf-worker.js",
    } <= packaged
    assert {"async-sheet-export.js", "async-sheet-switcher.js", "async-sheet-core.js"}.isdisjoint(packaged)
    for component in ("Sheet", "SheetExport", "SheetSwitcher"):
        source = (ROOT / f"src/components/extensions/{component}.tsx").read_text(encoding="utf-8")
        assert 'webpackChunkName: "async-sheet"' in source
    assert not any(re.fullmatch(r"async-(?:g2|s2)(?:-.+)?\.js", name) for name in packaged)
    assert all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.js", name) for name in packaged)


def test_package_versions_are_synchronized():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    package_info = json.loads((PACKAGE / "package-info.json").read_text(encoding="utf-8"))
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert package["version"] == package_info["version"] == dac.__version__ == "0.1.1"
    assert package["peerDependencies"]["react"] == "^18.3.1 || ^19.0.0"
    assert package["peerDependencies"]["react-dom"] == "^18.3.1 || ^19.0.0"
    assert package["devDependencies"]["react"] == package["devDependencies"]["react-dom"] == "18.3.1"
    assert package["devDependencies"]["@types/react"].startswith("^18.")
    assert package["devDependencies"]["@types/react-dom"].startswith("^18.")
    assert '"dash>=3.0.0"' in pyproject


def test_javascript_bundle_externalizes_react():
    bundle = (PACKAGE / "dash_antd_components.js").read_text(encoding="utf-8")

    assert 'require("react")' in bundle[:500]
    assert 'require("react-dom/client")' in bundle[:500]
    assert "node_modules/react/cjs/react" not in bundle
    assert "node_modules/react-dom/cjs/react-dom-client" not in bundle
