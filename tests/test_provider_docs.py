from pathlib import Path

from docs.examples.other.happy_provider import DEMOS as HAPPY_DEMOS
from docs.examples.other.style_provider import DEMOS as STYLE_DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_style_provider_page_has_executable_examples():
    markdown = (ROOT / "docs/other/style-provider.md").read_text(encoding="utf-8")
    assert [demo.id for demo in STYLE_DEMOS] == ["style-provider-layer", "style-provider-transformers"]
    assert all(f"<!-- demo:{demo.id} -->" in markdown for demo in STYLE_DEMOS)
    assert 'transformers=["autoPrefix", "px2rem"]' in STYLE_DEMOS[1].python_source
    assert 'hashPriority="high"' in STYLE_DEMOS[1].python_source


def test_happy_provider_page_has_basic_and_dash_examples():
    markdown = (ROOT / "docs/other/happy-provider.md").read_text(encoding="utf-8")
    assert [demo.id for demo in HAPPY_DEMOS] == ["happy-provider-basic", "happy-provider-controlled"]
    assert all(f"<!-- demo:{demo.id} -->" in markdown for demo in HAPPY_DEMOS)
    assert 'Output("happy-provider-controlled", "disabled")' in HAPPY_DEMOS[1].python_callback


def test_docs_theme_defaults_to_persisted_system_preference():
    source = (ROOT / "docs/app.py").read_text(encoding="utf-8")
    assert 'id="usage-preferences"' in source
    assert 'storage_type="local"' in source
    assert '"theme": "system"' in source
    assert "{theme:'system', compact:false" in source
