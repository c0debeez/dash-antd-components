import ast
from pathlib import Path


EXAMPLES = Path(__file__).resolve().parents[1] / "docs" / "examples"


def test_examples_do_not_use_html_pre_for_output_containers():
    offenders = [path for path in EXAMPLES.rglob("*.py") if "html.Pre(" in path.read_text(encoding="utf-8")]

    assert offenders == []


def test_example_prism_code_is_not_initialized_with_component_lists():
    offenders = []
    for path in EXAMPLES.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "dac"
                and node.func.attr == "Prism"
                and node.args
                and isinstance(node.args[0], (ast.List, ast.Tuple, ast.Dict))
            ):
                offenders.append(f"{path.relative_to(EXAMPLES)}:{node.lineno}")

    assert offenders == []
