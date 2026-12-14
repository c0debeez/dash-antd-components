import json
from pathlib import Path

import dash_antd_components as dac


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path(dac.__file__).parent


def test_highlight_replaces_prism_public_api_and_assets():
    assert hasattr(dac, "Highlight")
    assert not hasattr(dac, "Prism")
    assert not (PACKAGE / "Prism.py").exists()
    assert not list(PACKAGE.glob("async-prism*.js"))
    assert (PACKAGE / "async-highlight.js").exists()
    assert (PACKAGE / "async-highlight-shared.js").exists()
    lazy_paths = {
        item["relative_package_path"]
        for item in dac._js_dist
        if item.get("async") == "lazy"
    }
    assert {"async-highlight.js", "async-highlight-shared.js"} <= lazy_paths


def test_mermaid_lazy_resource_and_display_props():
    assert (PACKAGE / "async-mermaid.js").is_file()
    assert any(
        item.get("relative_package_path") == "async-mermaid.js" and item.get("async") == "lazy"
        for item in dac._js_dist
    )
    props = dict(code="flowchart TD\nA --> B", ariaLabel="Review flow")
    diagram = dac.Mermaid(**props).to_plotly_json()
    assert diagram["type"] == "Mermaid"
    assert diagram["props"] == props
    assert {"view", "filename", "showToolbar"}.isdisjoint(dac.Mermaid(**props)._prop_names)
    assert dac.Markdown(mermaid=False).to_plotly_json()["props"]["mermaid"] is False


def test_highlight_serializes_all_supported_controls():
    component = dac.Highlight(
        id="highlight-contract",
        code="<script>alert('safe text')</script>\n",
        language="mermaid",
        theme="nightOwl",
        copyable=True,
        wrapLongLines=True,
        showLineNumbers=True,
        ariaLabel="Source code",
    )
    payload = json.loads(json.dumps(component.to_plotly_json()))
    assert payload["type"] == "Highlight"
    assert payload["props"]["language"] == "mermaid"
    assert payload["props"]["theme"] == "nightOwl"
    assert payload["props"]["code"].endswith("\n")
    assert payload["props"]["showLineNumbers"] is True


def test_highlight_uses_shared_react_renderer_instead_of_html_injection():
    renderer = (ROOT / "src/utils/highlight.tsx").read_text()
    highlight = (ROOT / "src/components/fragments/Highlight.tsx").read_text()
    markdown = (ROOT / "src/components/fragments/Markdown.tsx").read_text()
    assert 'from "prism-react-renderer"' in renderer
    assert "HighlightedCode" in highlight and "HighlightedCode" in markdown
    assert "dangerouslySetInnerHTML" not in highlight + markdown + renderer
    manifest = json.loads((ROOT / "package.json").read_text())
    assert "prism-react-renderer" in manifest["dependencies"]
    assert "prismjs" not in manifest["dependencies"]
    assert "@types/prismjs" not in manifest["devDependencies"]
