"""Public API and distribution contracts required for a release."""

from __future__ import annotations

import gzip
import json
import os
import re
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path

import pytest
import yaml
from packaging.requirements import Requirement

import dash_antd_components as dac
from dash_antd_components import _imports_

ROOT = Path(__file__).parents[1]
PACKAGE = ROOT / "dash_antd_components"


def test_readme_python_examples():
    blocks = re.findall(r"```python\n(.*?)\n```", (ROOT / "README.md").read_text(encoding="utf-8"), re.S)
    assert blocks
    subprocess.run(
        [sys.executable, "-c", "__name__ = 'readme'\n" + "\n".join(blocks)],
        cwd=ROOT,
        check=True,
    )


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

    assert len(dac.__all__) == 141
    assert {"SheetSwitcher", "SheetExport"}.isdisjoint(dac.__all__)
    assert len(dac.__all__) == len(set(dac.__all__))
    assert set(dac.__all__) == set(_imports_.__all__) == set(metadata) == exports
    assert {"Chart", "Sheet"} <= exports
    assert "Mermaid" not in exports
    assert {"ScrollArea", "Marquee", "Command"} <= exports
    assert {"JsonTree", "JsonViewer"} <= exports
    assert {
        "AlertErrorBoundary",
        "G2",
        "S2",
        "ThemeToken",
        "LunarCalendar",
        "PDFViewer",
        "SliderCaptcha",
        "Shortcut",
        "MediaQuery",
        "SizeObserver",
        "ViewObserver",
    }.isdisjoint(exports)
    for removed in ("SliderCaptcha", "Shortcut", "MediaQuery", "SizeObserver", "ViewObserver"):
        assert not (PACKAGE / f"{removed}.py").exists()


def test_semantic_dom_registry_is_not_packaged():
    assert not (PACKAGE / "semantic-dom.json").exists()
    generated = ROOT / "build" / "semantic-dom.json"
    semantic_dom = json.loads(generated.read_text(encoding="utf-8"))
    assert {"Button", "Table", "Tree"} <= semantic_dom.keys() <= component_metadata().keys()


def test_navigation_progress_path_boundaries():
    subprocess.run(["node", "tests/js/navigation-progress.cjs"], cwd=ROOT, check=True)


def test_navigation_progress_replaces_old_public_name():
    descriptor = dac.NavigationProgress(spinning=True, progress=50).to_plotly_json()

    assert descriptor["type"] == "NavigationProgress"
    assert descriptor["props"] == {"children": None, "spinning": True, "progress": 50}
    assert "NavigationProgress" in component_metadata()
    assert not hasattr(dac, "LoadingBar")
    assert not (PACKAGE / "LoadingBar.py").exists()
    assert not hasattr(dac, "TopProgress")
    assert not (PACKAGE / "TopProgress.py").exists()


def test_generated_package_artifacts_are_ignored_by_git():
    generated = (
        "icons.py",
        "NavigationProgress.py",
        "_imports_.py",
        "dash_antd_components.js",
        "proptypes.js",
        "async-chart.js",
        "metadata.json",
        "package-info.json",
        "py.typed",
    )
    for filename in generated:
        result = subprocess.run(
            ["git", "check-ignore", "--quiet", "--no-index", f"dash_antd_components/{filename}"],
            cwd=ROOT,
            check=False,
        )
        assert result.returncode == 0, filename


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
    assert not any(name.startswith("async-rich-text") for name in packaged)
    assert not any(name.startswith("RichText") for name in vars(dac))
    assert not list(PACKAGE.glob("RichText*.py"))
    assert {
        "async-chart.js",
        "async-chart-ava.js",
        "async-chart-components.js",
        "async-count.js",
        "async-event-source.js",
        "async-infographic-designs.js",
        "async-json-tree.js",
        "async-json-viewer.js",
        "async-menu.js",
        "async-menu-shared.js",
        "async-sanitizer.js",
        "async-sheet.js",
        "async-viz-lodash.js",
        "async-viz-shared.js",
        "async-viz-canvas-shared.js",
    } <= packaged
    assert {"async-sheet-export.js", "async-sheet-core.js", "async-sheet-switcher.js", "async-dnd-shared.js"}.isdisjoint(packaged)
    source = (ROOT / "src/components/extensions/Sheet.tsx").read_text(encoding="utf-8")
    assert 'webpackChunkName: "async-sheet"' in source
    assert not any(re.fullmatch(r"async-(?:g2|s2)(?:-.+)?\.js", name) for name in packaged)
    assert all(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*\.js", name) for name in packaged)


def test_javascript_file_transfer_budget():
    assert (PACKAGE / "dash_antd_components.js").is_file()
    for bundle in PACKAGE.glob("*.js"):
        size = len(gzip.compress(bundle.read_bytes(), compresslevel=6))
        assert size <= 200 * 1024, f"{bundle.name}: {size / 1024:.1f} KiB exceeds 200 KiB"


def test_visualization_chunks_load_only_with_their_component():
    groups = json.loads((ROOT / "build/chunk-groups.json").read_text(encoding="utf-8"))
    for filename, owner in (
        ("async-chart-components.js", "async-chart"),
        ("async-infographic-designs.js", "async-infographic"),
    ):
        assert {name for name, files in groups.items() if filename in files} == {owner}


def test_component_first_load_budgets():
    groups = json.loads((ROOT / "build/chunk-groups.json").read_text(encoding="utf-8"))
    assert {"async-json-tree.js", "async-tree.js", "async-highlight-shared.js"}.isdisjoint(groups["async-json-viewer"])
    assert len(gzip.compress((PACKAGE / "async-json-viewer.js").read_bytes(), compresslevel=6)) <= 15 * 1024
    budgets = {
        ("chart",): 380,
        ("sheet",): 325,
        ("infographic",): 305,
        ("chart", "sheet"): 550,
        ("tree",): 75,
        ("json-tree",): 96,
        ("select",): 81,
        ("table",): 131,
        ("tree", "json-tree", "table", "select"): 217,
    }
    for names, kib in budgets.items():
        files = {file for name in names for file in groups[f"async-{name}"]}
        assert {f"async-{name}.js" for name in names} <= files
        assert {"async-dnd.js"}.isdisjoint(files)
        if "sheet" not in names:
            assert "async-viz-lodash.js" not in files
        size = sum(len(gzip.compress((PACKAGE / file).read_bytes(), compresslevel=6)) for file in files)
        assert size <= kib * 1024, f"{names}: {size / 1024:.1f} KiB exceeds {kib} KiB"


def test_lottie_svg_contract():
    settings = {"title": "Orbit", "preserveAspectRatio": "xMidYMid meet"}
    animation = dac.Lottie(src="animation.json", rendererSettings=settings)
    assert animation.to_plotly_json()["props"]["rendererSettings"] == settings
    assert "renderer" not in animation.available_properties
    assert "renderer" not in component_metadata()["Lottie"]["props"]
    assert "async-lottie.js" in {
        resource["relative_package_path"] for resource in dac._js_dist if resource.get("async") == "lazy"
    }


def test_visualization_and_highlight_transfer_budgets():
    # Production gzip sizes (KiB), with about 10% headroom for dependency patches.
    budgets = {
        "chart-components": 50,
        "chart-ava": 47,
        "infographic-designs": 65,
        "lottie": 60,
        "sheet": 160,
        "viz-canvas-shared": 155,
        "viz-shared": 80,
        "highlight-shared": 32,
        "highlight": 2,
        "markdown": 54,
    }
    for name, kib in budgets.items():
        path = PACKAGE / f"async-{name}.js"
        size = len(gzip.compress(path.read_bytes(), compresslevel=6))
        assert size <= kib * 1024, f"{path.name}: {size / 1024:.1f} KiB exceeds {kib} KiB"


def test_border_beam_shares_the_input_chunk():
    assert "host" not in component_metadata()["BorderBeam"]["props"]
    for source_path in ("other/BorderBeam.tsx", "dataEntry/Input.tsx"):
        source = (ROOT / "src/components/core" / source_path).read_text(encoding="utf-8")
        assert 'webpackChunkName: "async-form-controls"' in source
        assert "<AsyncBoundary" in source

    main = (PACKAGE / "dash_antd_components.js").read_text(encoding="utf-8")
    entry = (PACKAGE / "async-form-controls.js").read_text(encoding="utf-8")
    assert "data-dac-border-beam-host" in main
    assert "antBorderBeamMove" not in main
    assert "antBorderBeamMove" in entry
    assert not list(PACKAGE.glob("async-border-beam*.js"))
    assert any(
        resource["relative_package_path"] == "async-form-controls.js" and resource.get("async") == "lazy"
        for resource in dac._js_dist
    )


def test_package_versions_are_synchronized():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    package_info = json.loads((PACKAGE / "package-info.json").read_text(encoding="utf-8"))
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")

    assert package["version"] == package_info["version"] == dac.__version__ == version("dash-ant-design")
    assert package["peerDependencies"]["react"] == "^19.2.4"
    assert package["peerDependencies"]["react-dom"] == "^19.2.4"
    assert package["devDependencies"]["react"] == package["devDependencies"]["react-dom"] == "19.2.4"
    assert package["devDependencies"]["@types/react"].startswith("^19.")
    assert package["devDependencies"]["@types/react-dom"].startswith("^19.")
    assert '"dash>=4.5.0"' in pyproject


def test_lockfile_resolves_one_react_runtime():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    packages = yaml.safe_load((ROOT / "pnpm-lock.yaml").read_text(encoding="utf-8"))["packages"]
    for name in ("react", "react-dom", "@types/react", "@types/react-dom"):
        versions = [key.removeprefix(f"{name}@") for key in packages if key.startswith(f"{name}@")]
        assert len(versions) == 1, (name, versions)
        if name.startswith("@types/"):
            assert versions[0].startswith("19.")
        else:
            assert versions[0] == package["devDependencies"][name]


def test_javascript_bundle_externalizes_react():
    bundle = (PACKAGE / "dash_antd_components.js").read_text(encoding="utf-8")

    assert 'require("react")' in bundle[:500]
    assert 'require("react-dom/client")' in bundle[:500]
    assert "node_modules/react/cjs/react" not in bundle
    assert "node_modules/react-dom/cjs/react-dom-client" not in bundle


def test_dash_requirement_requires_react_19_capable_renderer():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    requirement = re.search(r'"(dash>=[^"]+)"', pyproject)
    assert requirement is not None
    specifier = Requirement(requirement.group(1)).specifier
    for version in ("2.18.2", "3.4.0", "4.4.1", "4.5.0rc2"):
        assert not specifier.contains(version, prereleases=True)
    for version in ("4.5.0", "4.6.0"):
        assert specifier.contains(version, prereleases=True)


@pytest.mark.parametrize("initial_version", [None, "18.3.1", "19.2.4"])
def test_import_selects_react_19(initial_version):
    environment = dict(os.environ)
    if initial_version is None:
        environment.pop("REACT_VERSION", None)
    else:
        environment["REACT_VERSION"] = initial_version

    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import json; from dash import _dash_renderer; import dash_antd_components; "
            "print(json.dumps(_dash_renderer._js_dist_dependencies[0]['relative_package_path']))",
        ],
        env=environment,
        cwd=ROOT,
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stderr
    paths = json.loads(result.stdout.splitlines()[-1])
    for mode, suffix in (("prod", ".min.js"), ("dev", ".js")):
        for name in ("react", "react-dom"):
            scripts = [path for path in paths[mode] if path.startswith(f"deps/{name}@")]
            assert scripts == [f"deps/{name}@19.2.4{suffix}"]


def test_removed_pdf_viewer_has_no_dependencies_or_resources():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert {"react-pdf", "pdfjs-dist"}.isdisjoint(package["dependencies"])
    assert not hasattr(dac, "PDFViewer")
    assert not (PACKAGE / "PDFViewer.py").exists()
    assert not list(PACKAGE.glob("async-pdf-*.js"))


def test_removed_media_components_have_no_dependencies_or_resources():
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert {"hls.js", "@tabler/icons-react"}.isdisjoint(package["dependencies"])
    assert not any(name.startswith(("Audio", "Video")) for name in dac.__all__)
    assert not list(PACKAGE.glob("Audio*.py"))
    assert not list(PACKAGE.glob("Video*.py"))
    removed_chunks = (
        *PACKAGE.glob("async-audio*.js"),
        *PACKAGE.glob("async-video*.js"),
        *(p for p in (PACKAGE / "async-media-shared.js",) if p.exists()),
    )
    assert not removed_chunks
    registered = {resource.get("relative_package_path") for resource in dac._js_dist}
    assert not any(
        isinstance(name, str)
        and (name.startswith(("async-audio", "async-video")) or name == "async-media-shared.js")
        for name in registered
    )
    assert "async-media.js" in registered
