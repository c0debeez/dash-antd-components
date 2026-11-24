"""Application services for streaming Markdown endpoints."""

from collections.abc import Iterator

from fastapi.sse import ServerSentEvent

from .sse import sse_event


def markdown_chunks(locale: str) -> list[str]:
    """Return localized chunks for the streaming Markdown example."""
    if locale == "en-us":
        return [
            "# SSE streaming Markdown\n\n",
            "Content is received chunk by chunk by `EventSource` and passed to `Markdown` in real time.\n\n",
            "## Live content\n\n",
            "- The first chunk has arrived\n",
            "- The second chunk is rendering\n\n",
            "```python\n",
            "dac.EventSource(url='/markdown-sse')\n",
            "```\n",
        ]
    return [
        "# SSE 流式 Markdown\n\n",
        "内容由 `EventSource` 逐块接收，并实时传递给 `Markdown`。\n\n",
        "## 实时内容\n\n",
        "- 第一段已经到达\n",
        "- 第二段正在渲染\n\n",
        "```python\n",
        "dac.EventSource(url='/markdown-sse')\n",
        "```\n",
    ]


def markdown_events(locale: str) -> Iterator[ServerSentEvent]:
    """Generate localized server-sent events."""
    return (sse_event(index, chunk) for index, chunk in enumerate(markdown_chunks(locale)))


def markdown_syntax_events(demo: str, locale: str) -> Iterator[ServerSentEvent]:
    """Generate server-sent events for an incomplete-Markdown syntax demo."""
    from ...layouts.extensions.markdown.layout import STREAM_DEMOS, STREAM_DEMOS_EN

    demos = STREAM_DEMOS_EN if locale == "en-us" else STREAM_DEMOS
    content = demos.get(demo, demos["mixed"])
    return (sse_event(index // 16, content[index : index + 16]) for index in range(0, len(content), 16))
