import re
from pathlib import Path

import dash_antd_components as dac
from docs.examples.data_display.tag import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]


def test_tag_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "tag-basic",
        "tag-colorful",
        "tag-status",
        "tag-icon",
        "tag-variants",
        "tag-close",
        "tag-checkable",
        "tag-checkable-group",
        "tag-links-disabled",
        "tag-style-class",
        "tag-dash-state",
    ]


def test_tag_examples_use_current_components_and_callbacks():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    close_tag = by_id["tag-close"].layout().children[0]
    assert isinstance(close_tag, dac.Tag)
    assert close_tag.closable is True
    assert isinstance(close_tag.closeIcon, dac.Icon)

    checkable = by_id["tag-checkable"].layout().children[0]
    assert isinstance(checkable, dac.CheckableTag)
    assert checkable.checked is True

    group = by_id["tag-checkable-group"].layout().children[0]
    assert isinstance(group, dac.CheckableTagGroup)
    assert group.value == "movies"

    assert 'Input("tag-close-control", "n_closes")' in by_id["tag-close"].python_callback
    assert 'Input("tag-checkable", "checked")' in by_id["tag-checkable"].python_callback
    assert 'Input("tag-state", "value")' in by_id["tag-dash-state"].python_callback
    assert by_id["tag-dash-state"].source == "dash"


def test_tag_semantic_styles_resolve_named_functions_and_theme_tokens():
    style_source = next(demo for demo in DEMOS if demo.id == "tag-style-class").javascript_source

    assert "var(--ant-color-border)" in style_source
    assert "var(--ant-color-purple-bg)" in style_source

    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = set(re.findall(r"dacfuncs\.([A-Za-z_$][\w$]*\.[A-Za-z_$][\w$]*)\s*=", demo.javascript_source))
        assert definitions == references, demo.id

    for filename in ("Tag.tsx", "CheckableTag.tsx", "CheckableTagGroup.tsx"):
        source = (ROOT / "src/components/fragments" / filename).read_text(encoding="utf-8")
        assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in source


def test_tag_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-display/tag.md").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.tag.block-1 -->" in markdown
    assert "<!-- i18n:document.tag.block-2 -->" in markdown
    assert "<!-- api:Tag,CheckableTag,CheckableTagGroup -->" in markdown
