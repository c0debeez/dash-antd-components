import asyncio
import inspect
from typing import Any, cast

from src.api.services.infographic import generate_infographic_events
from src.api.services.llm_fixtures import prerecorded_response
from src.callbacks.extensions import infographic as infographic_callbacks
from src.layouts.extensions.infographic.layout import (
    DEMOS,
    INFOGRAPHIC_LLM_PROMPT,
    INFOGRAPHIC_LLM_PROMPT_EN,
    LLM_START_JS,
    llm_generation,
)

from dash_antd_components.prompts import infographic


def test_infographic_system_prompt_matches_official_contract():
    assert infographic.system_prompt.startswith("# 信息图语法生成规范")
    assert "Critical: Output Language Follows User Input" in infographic.system_prompt
    assert "infographic <template-name>" in infographic.system_prompt
    assert "## 自检清单" in infographic.system_prompt


def test_infographic_service_streams_prerecorded_syntax():
    async def collect_events(prompt):
        return [event async for event in generate_infographic_events(prompt)]

    for prompt in (INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN):
        events = asyncio.run(collect_events(prompt))
        assert len(events) > 10
        assert all("event: llm-error" not in event for event in events)
        assert "infographic list-row-horizontal-icon-arrow" in "".join(events)
        assert prerecorded_response("infographic", prompt).startswith("```infographic")


def test_infographic_service_streams_unknown_prompt_errors_for_dash_on_error():
    async def collect_events():
        return [
            event
            async for event in generate_infographic_events("Build an infographic")
        ]

    assert asyncio.run(collect_events()) == [
        "id: 0\nevent: llm-error\ndata: This demo only supports its predefined prompts.\n\n"
    ]


def test_documented_openai_example_switches_source_by_locale():
    demo = next(item for item in DEMOS if item.id == "infographic-llm-generation")
    chinese_source = demo.python_source_for("zh-cn")
    english_source = demo.python_source_for("en-us")

    for source in (chinese_source, english_source):
        compile(source, "<infographic-openai-example>", "exec")
        assert "from openai import AsyncOpenAI" in source
        assert "client = AsyncOpenAI()" in source
        assert "await client.chat.completions.create" in source
        assert "stream=True" in source
        assert "infographic.system_prompt" in source
        assert 'State("infographic-llm-prompt", "value")' in source
        assert 'Output("infographic-llm-result", "options")' in source
        assert 'Output("infographic-llm-syntax", "code")' in source
        assert "from docs.extensions import openai" not in source
        assert "from flask" not in source

    assert INFOGRAPHIC_LLM_PROMPT in chinese_source
    assert INFOGRAPHIC_LLM_PROMPT_EN not in chinese_source
    assert "流式生成中..." in chinese_source
    assert "Generating..." not in chinese_source
    assert INFOGRAPHIC_LLM_PROMPT_EN in english_source
    assert INFOGRAPHIC_LLM_PROMPT not in english_source
    assert "Generating..." in english_source
    assert "流式生成中..." not in english_source


def test_llm_demo_uses_readonly_prompt_and_generates_syntax_with_infographic():
    layout = llm_generation()
    layout_children = cast(list[Any], layout.children)
    event_source = layout_children[0]
    result_children = cast(list[Any], layout_children[4].children)
    prompt = layout_children[1]
    syntax = result_children[0]
    infographic = result_children[1].children

    assert prompt.value == INFOGRAPHIC_LLM_PROMPT
    assert event_source.events == ["llm-error"]
    assert event_source.method == "POST"
    assert event_source.body == {"prompt": INFOGRAPHIC_LLM_PROMPT}
    assert prompt.readOnly is True
    assert "客户增长引擎" in INFOGRAPHIC_LLM_PROMPT
    assert "Customer Growth Engine" in INFOGRAPHIC_LLM_PROMPT_EN
    assert syntax.id == "infographic-llm-syntax"
    assert syntax.code == ""
    assert infographic.id == "infographic-llm-result"
    assert infographic.options == ""
    assert cast(dict[str, Any], infographic.export)["filename"] == "openai-infographic"
    assert syntax.style == {"minHeight": 200, "maxHeight": 320, "overflowY": "auto"}
    assert infographic.style == {"height": "100%", "width": "100%"}
    assert "flex-col" in layout_children[4].className


def test_runtime_llm_demo_sends_the_localized_prompt_to_openai_route():
    callback_source = inspect.getsource(infographic_callbacks)

    assert "LLM_START_JS" in callback_source
    assert "LLM_RENDER_JS" in callback_source
    assert 'Output("infographic-llm-source", "operation")' in callback_source
    assert 'Output("infographic-llm-source", "message")' in callback_source
    assert 'Input("infographic-llm-source", "message")' in callback_source
    assert "def on_error(message)" in callback_source
    assert 'message.get("event") == "llm-error"' in callback_source
    assert 'State("infographic-llm-prompt", "value")' in callback_source
    assert 'Output("infographic-llm-syntax", "code")' in callback_source
    assert 'Output("infographic-llm-result", "options")' in callback_source
    assert "encodeURIComponent" not in LLM_START_JS
    assert 'return [{prompt: String(prompt || "")}, "open", null]' in LLM_START_JS
