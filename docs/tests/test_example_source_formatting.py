import ast
import subprocess

import pytest
from ruff import find_ruff_bin
from src.layouts.registry import DEMOS
from src.utils.example_source import format_python_example


def test_imports_move_to_header_and_functions_are_separated():
    source = """import dash_antd_components as dac
layout = dac.Button("Generate")
from dash import Output, Input
def first(value):
    return value
import asyncio
from dash import Input
def second():
    import json
    return json.dumps({})
"""
    formatted = format_python_example(source)
    assert formatted.startswith("import asyncio\n\nfrom dash import Input, Output\n\nimport dash_antd_components as dac")
    assert formatted.count("from dash import ") == 1
    assert "\n\n\ndef first(value):\n" in formatted
    assert "\n\n\ndef second():\n" in formatted
    assert "    import json\n" in formatted
    assert format_python_example(formatted) == formatted


def test_formatting_preserves_docstrings_comments_and_string_contents():
    source = '''"""Example module."""
value = "First line\\nSecond line"
# Callback dependencies
from dash import Input  # Keep this explanation.

def helper():
    """Keep this docstring."""
    # Keep this comment.
    return value
'''
    formatted = format_python_example(source)
    assert formatted.startswith('"""Example module."""')
    assert "# Keep this explanation." in formatted
    assert "# Keep this comment." in formatted
    assert "# Callback dependencies" in formatted
    before = ast.parse(source)
    after = ast.parse(formatted)
    assert sorted(ast.dump(node) for node in before.body) == sorted(ast.dump(node) for node in after.body)


def test_empty_source_and_invalid_source():
    assert format_python_example("") == ""
    with pytest.raises(SyntaxError):
        format_python_example("def invalid(:")


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_all_demo_sources_have_header_imports_and_standard_spacing(locale, tmp_path):
    for demo in DEMOS.values():
        source = demo.python_source_for(locale)
        tree = ast.parse(source)
        body_started = False
        for index, statement in enumerate(tree.body):
            if index == 0 and isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant):
                if isinstance(statement.value.value, str):
                    continue
            if isinstance(statement, (ast.Import, ast.ImportFrom)):
                assert not body_started, demo.id
            else:
                body_started = True
        (tmp_path / f"{demo.id}.py").write_text(source + "\n", encoding="utf-8")

    result = subprocess.run(  # noqa: S603 - fixed formatter command against test-generated files.
        [str(find_ruff_bin()), "format", "--isolated", "--line-length", "130", "--check", str(tmp_path)],
        text=True,
        capture_output=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
