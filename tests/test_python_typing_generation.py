"""Types come from Dash's constructor, not a second hand-maintained schema."""

import ast
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from scripts.generate_python_typing import MARKER, annotate_component

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "dash_antd_components"


def test_annotations_are_idempotent_and_do_not_change_runtime_defaults():
    source = """import typing
class Example:
    def __init__(self, value: typing.Optional[str] = None, *, count: int = 0, **kwargs):
        self.arguments = (value, count, kwargs)
"""
    annotated = annotate_component(source, "Example")
    assert annotate_component(annotated, "Example") == annotated
    assert annotated.count(MARKER) == 1
    namespace = {}
    exec(compile(annotated, "<generated-component>", "exec"), namespace)  # noqa: S102 - generated fixture.
    example = namespace["Example"]()
    assert not hasattr(example, "value")
    assert not hasattr(example, "count")
    assert example.arguments == (None, 0, {})


def test_generation_rejects_untyped_parameters_instead_of_inventing_any():
    with pytest.raises(ValueError, match="Example.value"):
        annotate_component("class Example:\n    def __init__(self, value): pass\n", "Example")


def test_constructor_without_props_does_not_generate_an_empty_block():
    source = "class Example:\n    def __init__(self, **kwargs): pass\n"
    assert annotate_component(source, "Example") == source


def test_all_generated_instance_types_match_constructor_annotations():
    metadata = json.loads((PACKAGE / "metadata.json").read_text())
    assert (PACKAGE / "py.typed").exists()
    for definition in metadata.values():
        name = definition["displayName"]
        source = (PACKAGE / f"{name}.py").read_text()
        module = ast.parse(source, feature_version=(3, 10))
        component = next(node for node in module.body if isinstance(node, ast.ClassDef) and node.name == name)
        constructor = next(node for node in component.body if isinstance(node, ast.FunctionDef) and node.name == "__init__")
        expected = {
            argument.arg: ast.dump(argument.annotation)
            for argument in [*constructor.args.posonlyargs, *constructor.args.args, *constructor.args.kwonlyargs]
            if argument.arg != "self" and argument.annotation is not None
        }
        block = next(
            node for node in component.body if isinstance(node, ast.If) and ast.unparse(node.test) == "typing.TYPE_CHECKING"
        )
        actual = {
            node.target.id: ast.dump(node.annotation)
            for node in block.body
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
        }
        assert actual == expected, name
        assert annotate_component(source, name) == source, name


def test_pyright_checks_generated_instance_and_constructor_types(tmp_path):
    pyright = ROOT / "docs/node_modules/pyright/index.js"
    node = shutil.which("node")
    if node is None or not pyright.exists():
        pytest.skip("Install workspace JavaScript dependencies to test Pyright")
    sample = tmp_path / "typing_sample.py"
    source = """from typing_extensions import TypedDict, assert_type
import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType

button = dac.Button(disabled=True)
assert_type(button.disabled, bool | None)
button.disabled = False
button.disabled = 'wrong'  # expected error
dac.Button(disabled='wrong')  # expected error

AriaLabel = TypedDict("AriaLabel", {"aria-label": str})

def chart(network: bool, children: list[ChartSpecType], label: str):
    attrs: AriaLabel = {"aria-label": label}
    return dac.Chart(options={
        "type": "view", "data": [], "marginLeft": 0, "paddingLeft": 80 if network else 48,
        "scale": {"y": {"type": "log" if network else "linear", "domain": [0.001, 1]}},
        "axis": {"y": {"grid": True}}, "interaction": {"tooltip": {"shared": True}},
        "children": [{"type": "point", "padding": "auto", "tooltip": False,
                      "encode": {"y": {"type": "constant", "value": 0}}}, *children],
    }, responsive=True, **attrs)

dac.Chart(options={"paddingLeft": "wide"})  # expected error
dac.Chart(options={"marginLeft": "auto"})  # expected error
dac.Chart(options={"children": [{"type": "point", "padddingLeft": 4}]})  # expected error
"""
    sample.write_text(source)
    result = subprocess.run(  # noqa: S603 - local type checker and fixture.
        [node, str(pyright), "--project", str(ROOT / "docs/pyrightconfig.json"), str(sample), "--outputjson"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    report = json.loads(result.stdout)
    errors = [item for item in report["generalDiagnostics"] if item["severity"] == "error"]
    expected = [index for index, line in enumerate(source.splitlines()) if line.endswith("# expected error")]
    assert sorted(item["range"]["start"]["line"] for item in errors) == expected, errors
