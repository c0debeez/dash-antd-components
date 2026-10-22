import ast
import subprocess

import pytest
from ruff import find_ruff_bin
from src.layouts.registry import DEMOS
from src.utils.example_source import format_python_example, variable_annotations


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


def test_variable_annotations_become_assignments_without_losing_values_or_comments():
    source = """from typing import Literal

# Available button colors.
colors: tuple[
    Literal["default", "primary"], ...
] = (
    "default",  # Follow the default palette.
    "primary",
)

def build():
    颜色: list[str] = ["亮色", "暗色"]
    (selected): str = (
        "primary"
    )
    return 颜色, selected
"""
    formatted = format_python_example(source)
    assert "from typing import Literal" not in formatted
    assert "colors = (" in formatted
    assert '颜色 = ["亮色", "暗色"]' in formatted
    assert "# Available button colors." in formatted
    assert "# Follow the default palette." in formatted
    assert not list(variable_annotations(ast.parse(formatted)))
    original, simplified = {}, {}
    exec(source, original)  # noqa: S102 - executes only this test's fixed source fixture.
    exec(formatted, simplified)  # noqa: S102 - executes only the formatted fixed fixture.
    assert original["colors"] == simplified["colors"]
    assert original["build"]() == simplified["build"]()


def test_class_field_annotations_remain_available_at_runtime():
    source = """from typing import Literal, TypedDict

class Options(TypedDict):
    mode: Literal["light", "dark"]

class Settings:
    mode: Literal["light", "dark"] = "light"

options: Options = {"mode": "dark"}
"""
    formatted = format_python_example(source)
    assert "Literal" in formatted
    namespace = {}
    exec(formatted, namespace)  # noqa: S102 - verifies the fixed fixture's runtime field definitions.
    assert namespace["Options"].__required_keys__ == {"mode"}
    assert "mode" in namespace["Settings"].__annotations__
    assert namespace["options"] == {"mode": "dark"}


def test_example_dependencies_exclude_types_used_only_in_variable_annotations():
    button = DEMOS["button-color-variant"].python_source_for("zh-cn")
    table = DEMOS["table-basic"].python_source_for("zh-cn")
    assert "colors = (" in button
    assert "Literal" not in button
    assert "DATA = [" in table
    assert "TableRow" not in table
    assert "TypedDict" not in table


def test_notification_sources_assign_layout_and_localize_callback():
    basic = DEMOS["notification-basic"]
    destroy = DEMOS["notification-destroy"]
    state = DEMOS["notification-dash-state"]

    for locale in ("zh-cn", "en-us"):
        assert "layout = html.Div(" in destroy.python_source_for(locale)
        assert "layout = html.Div(" in basic.python_source_for(locale)
        assert 'Input("notification-state-notice", "operation")' not in state.python_source_for(locale)
        assert '"operation=None\\nn_clicks=0' not in state.python_source_for(locale)

    assert '"success": "成功通知"' in basic.python_source_for("zh-cn")
    assert '"success": "Success notification"' in basic.python_source_for("en-us")
    assert 'State("locale", "data")' not in basic.python_source_for("en-us")


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_all_demo_sources_have_header_imports_and_standard_spacing(locale, tmp_path):
    for demo in DEMOS.values():
        source = demo.python_source_for(locale)
        tree = ast.parse(source)
        assert not list(variable_annotations(tree)), demo.id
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
