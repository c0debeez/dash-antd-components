import asyncio
import inspect
from types import SimpleNamespace
from typing import Any, cast

from dash_antd_components.prompts import infographic
from docs.src.api.services.infographic import generate_infographic_events
from docs.src.callbacks.extensions import infographic as infographic_callbacks
from docs.src.config import Settings
from docs.src.layouts.extensions.infographic.layout import (
    DEMOS,
    INFOGRAPHIC_LLM_PROMPT,
    INFOGRAPHIC_LLM_PROMPT_EN,
    LLM_START_JS,
    llm_generation,
)


def test_infographic_system_prompt_matches_official_contract():
    assert infographic.system_prompt.startswith("# 信息图语法生成规范")
    assert "Critical: Output Language Follows User Input" in infographic.system_prompt
    assert "infographic <template-name>" in infographic.system_prompt
    assert "## 自检清单" in infographic.system_prompt


def test_infographic_service_streams_openai_chat_completion():
    calls = []
    chunks = [
        SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="infographic list-row"))]),
        SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="\ndata\n  title Demo"))]),
    ]

    class AsyncChunks:
        def __init__(self, values):
            self.values = iter(values)

        def __aiter__(self):
            return self

        async def __anext__(self):
            try:
                return next(self.values)
            except StopIteration as error:
                raise StopAsyncIteration from error

    async def create(**kwargs):
        calls.append(kwargs)
        return AsyncChunks(chunks)

    completions = SimpleNamespace(create=create)
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))

    async def collect_events():
        return [
            event
            async for event in generate_infographic_events(
                "Build an infographic",
                client,
                Settings(openai_model="test-model"),
            )
        ]

    events = asyncio.run(collect_events())

    assert calls == [
        {
            "model": "test-model",
            "messages": [
                {"role": "system", "content": infographic.system_prompt},
                {"role": "user", "content": "Build an infographic"},
            ],
            "stream": True,
        }
    ]
    assert events[0] == "id: 0\ndata: infographic list-row\n\n"
    assert events[1] == "id: 1\ndata: \ndata: data\ndata:   title Demo\n\n"


def test_infographic_service_streams_configuration_errors_for_dash_on_error():
    class UnexpectedCompletions:
        async def create(self, **kwargs):
            raise AssertionError(f"OpenAI should not be called: {kwargs}")

    client = SimpleNamespace(chat=SimpleNamespace(completions=UnexpectedCompletions()))

    async def collect_events():
        return [
            event
            async for event in generate_infographic_events(
                "Build an infographic",
                client,
                Settings(openai_model="=deepseek-ai/deepseek-v4-flash-0731"),
            )
        ]

    assert asyncio.run(collect_events()) == [
        "id: 0\nevent: llm-error\ndata: OPENAI_MODEL 配置无效：模型名称不能以 '=' 开头。\n\n"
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
