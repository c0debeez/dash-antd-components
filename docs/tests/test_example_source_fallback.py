"""Example viewing remains available without deployment-time formatter binaries."""

import ast
import subprocess

import pytest
from loguru import logger
from src.callbacks.app.code_viewer import demo_code
from src.layouts.registry import DEMOS

from src.utils import example_source


@pytest.fixture(autouse=True)
def clear_source_caches():
    example_source._formatter_binary.cache_clear()
    example_source.format_python_example.cache_clear()
    demo_code.cache_clear()
    yield
    example_source._formatter_binary.cache_clear()
    example_source.format_python_example.cache_clear()
    demo_code.cache_clear()


def missing_binary():
    raise FileNotFoundError("Could not find the ruff binary")


def test_missing_binary_preserves_source_and_warns_once(monkeypatch):
    monkeypatch.setattr(example_source, "find_ruff_bin", missing_binary)

    def unexpected_process(*args, **kwargs):
        pytest.fail("Do not start a subprocess when the formatter is missing")

    monkeypatch.setattr(example_source.subprocess, "run", unexpected_process)
    messages = []
    sink = logger.add(lambda message: messages.append(message.record["message"]), level="WARNING")
    try:
        for value in (1, 2):
            result = example_source.format_python_example(f"# Keep comment\nvalue: int = {value}\n")
            assert "# Keep comment" in result
            assert f"value = {value}" in result
            ast.parse(result)
        assert len(messages) == 1
        assert "Ruff binary unavailable" in messages[0]
    finally:
        logger.remove(sink)


@pytest.mark.parametrize(
    "error",
    [FileNotFoundError(), PermissionError(), subprocess.TimeoutExpired("ruff", 5), subprocess.CalledProcessError(1, "ruff")],
)
def test_unusable_formatter_does_not_break_example_viewing(monkeypatch, error):
    monkeypatch.setattr(example_source, "find_ruff_bin", lambda: "/missing/ruff")

    def failed_process(*args, **kwargs):
        assert kwargs["timeout"] == 5
        raise error

    monkeypatch.setattr(example_source.subprocess, "run", failed_process)
    assert example_source.format_python_example("value: int = 1") == "value = 1"


def test_missing_formatter_does_not_hide_invalid_python(monkeypatch):
    monkeypatch.setattr(example_source, "find_ruff_bin", missing_binary)
    with pytest.raises(SyntaxError):
        example_source.format_python_example("def invalid(:")


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_all_examples_and_dynamic_code_viewer_work_without_ruff(monkeypatch, locale):
    monkeypatch.setattr(example_source, "find_ruff_bin", missing_binary)
    for demo in DEMOS.values():
        ast.parse(demo.python_source_for(locale))
    for demo_id in ("chart-gallery", "sheet-dynamic", "sheet-theme", "sheet-population-analysis"):
        source, _ = demo_code(demo_id, locale, None, None, None, None, None)
        assert source
        ast.parse(source)
