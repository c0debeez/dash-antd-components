from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
PROPS_ROOT = ROOT / "src" / "props"
EVENT_FUNCTION_REFERENCE = re.compile(
    r"^\s*(?P<event>on[A-Z][A-Za-z0-9_]*)\??:\s*FunctionProps\s*;",
    re.MULTILINE,
)
COMPONENT_DESCRIPTOR = re.compile(
    r"['\"]?namespace['\"]?\s*:\s*['\"]dash_(?:antd|html)_components['\"]",
)


def test_plain_component_events_do_not_expose_function_references():
    references = []
    for path in sorted(PROPS_ROOT.rglob("*.ts")):
        source = path.read_text(encoding="utf-8")
        references.extend(
            (path.relative_to(ROOT).as_posix(), match.group("event")) for match in EVENT_FUNCTION_REFERENCE.finditer(source)
        )

    # Web Share and similar privileged browser APIs must execute in the
    # original trusted click gesture and cannot wait for a Dash round trip.
    assert references == [("src/props/button.ts", "onClick")]


def test_function_reference_protocol_matches_dmc_style():
    props = (PROPS_ROOT / "common.ts").read_text(encoding="utf-8")
    resolver = (ROOT / "src" / "utils" / "funcs.ts").read_text(encoding="utf-8")

    assert "function: string;" in props
    assert "options?: any;" in props
    assert "version?:" not in props
    assert "namespace?:" not in props
    assert "prop.version" not in resolver
    assert "prop.namespace" not in resolver
    assert "registerDashAntdFunction" not in resolver


def test_render_props_are_only_normalized_when_the_component_received_them():
    adapter = (ROOT / "src" / "utils" / "antd.tsx").read_text(encoding="utf-8")

    assert "if (!Object.prototype.hasOwnProperty.call(resolved, key)) return;" in adapter


def test_function_reference_examples_return_react_elements():
    descriptors = []
    examples_root = ROOT / "docs" / "examples"

    for path in sorted(examples_root.rglob("*.py")):
        if COMPONENT_DESCRIPTOR.search(path.read_text(encoding="utf-8")):
            descriptors.append(path.relative_to(ROOT).as_posix())

    app_source = (ROOT / "docs" / "app.py").read_text(encoding="utf-8")
    bundle_source = (ROOT / "assets" / "bundle.js").read_text(encoding="utf-8")
    generated_functions = bundle_source.split("/* BEGIN GENERATED DEMO FUNCTIONS */", 1)[1].split(
        "/* END GENERATED DEMO FUNCTIONS */", 1
    )[0]
    overview_javascript = app_source.split("FUNCTION_PROPS_COMPONENT_JAVASCRIPT_CODE =", 1)[1].split('\n"""', 1)[0]

    assert descriptors == []
    assert "React.createElement(" in overview_javascript
    assert "window.dash_antd_components" in overview_javascript
    assert COMPONENT_DESCRIPTOR.search(overview_javascript) is None
    assert COMPONENT_DESCRIPTOR.search(generated_functions) is None


def test_function_props_overview_documents_direct_registry_assignment():
    app_source = (ROOT / "docs" / "app.py").read_text(encoding="utf-8")
    chinese_catalog = (ROOT / "docs" / "locales" / "zh_CN" / "LC_MESSAGES" / "docs.po").read_text(encoding="utf-8")

    assert "FUNCTION_PROPS_BASIC_JAVASCRIPT_CODE" in app_source
    assert "window.dashAntdFunctions" in app_source
    component_example = app_source.split("FUNCTION_PROPS_COMPONENT_JAVASCRIPT_CODE =", 1)[1].split('\n"""', 1)[0]
    assert component_example.index("var dacfuncs = window.dashAntdFunctions") < component_example.index(
        "const dac = window.dash_antd_components"
    )
    assert "dacfuncs.tagRender = function" in app_source
    assert "window.dashAntd.register" not in app_source
    assert "Function Props 函数属性" in chinese_catalog
    assert "Function Props 是功能名称" not in chinese_catalog
    assert "window.dashAntdFunctions" in chinese_catalog
    assert "register(namespace, functions)" not in chinese_catalog
    assert "registerFunction(namespace, name, fn)" not in chinese_catalog
    assert "Dash Mantine" not in chinese_catalog
    assert "DMC" not in chinese_catalog


def test_documentation_chrome_uses_clientside_callbacks_for_button_state():
    app_source = (ROOT / "docs" / "app.py").read_text(encoding="utf-8")
    bundle = (ROOT / "assets" / "bundle.js").read_text(encoding="utf-8")

    assert 'onClick={"function": "layout.toggleSider"}' not in app_source
    assert 'onClick={"function": "search.toggleMobile"}' not in app_source
    assert 'ClientsideFunction(namespace="docs", function_name="toggleSider")' in app_source
    assert 'ClientsideFunction(namespace="docs", function_name="toggleMobileSearch")' in app_source
    assert "window.dash_clientside = Object.assign" in bundle
    assert "toggleSider: function (nClicks, collapsed)" in bundle
    assert "toggleMobileSearch: function (nClicks, expanded)" in bundle
