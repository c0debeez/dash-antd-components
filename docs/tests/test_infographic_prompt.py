import inspect

from src.callbacks.extensions import infographic as infographic_callbacks
from src.layouts.extensions.infographic.layout import (
    DEMOS,
    INFOGRAPHIC_LLM_PROMPT,
    INFOGRAPHIC_LLM_PROMPT_EN,
    prerecorded_example,
    prerecorded_syntax,
)

from dash_antd_components.prompts import infographic


def test_infographic_system_prompt_matches_official_contract():
    assert infographic.system_prompt.startswith("# 信息图语法生成规范")
    assert "Critical: Output Language Follows User Input" in infographic.system_prompt
    assert "infographic <template-name>" in infographic.system_prompt
    assert "## 自检清单" in infographic.system_prompt


def test_prerecorded_infographic_is_visible_without_a_generation_request():
    syntax, container = prerecorded_example().to_plotly_json()["props"]["children"]
    component = container.children
    assert syntax.id == "infographic-example-syntax"
    assert component.id == "infographic-example-result"
    assert syntax.code == component.options == prerecorded_syntax(INFOGRAPHIC_LLM_PROMPT)
    assert component.options.startswith("infographic ")
    assert not component.options.startswith("```")


def test_localized_example_sources_are_standalone_component_code():
    demo = next(item for item in DEMOS if item.id == "infographic-prerecorded")
    for locale, prompt in (("zh-cn", INFOGRAPHIC_LLM_PROMPT), ("en-us", INFOGRAPHIC_LLM_PROMPT_EN)):
        source = demo.python_source_for(locale)
        compile(source, "<infographic-prerecorded>", "exec")
        assert "dac.Infographic(" in source
        assert "EventSource" not in source
        assert "AsyncOpenAI" not in source
        assert "@app.server" not in source
        assert prerecorded_syntax(prompt).splitlines()[0] in source


def test_runtime_uses_local_fixture_callbacks_without_event_source():
    source = inspect.getsource(infographic_callbacks)
    assert 'Input("locale", "data")' in source
    assert 'Input("infographic-example-result", "id")' in source
    assert 'Output("infographic-example-result", "options")' in source
    assert "prerecorded_syntax(prompt)" in source
    assert "infographic-llm-source" not in source
