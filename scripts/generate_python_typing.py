"""Complete Dash-generated inline types without maintaining separate stubs."""

import ast
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "dash_antd_components"
MARKER = "# Instance types derived from the generated constructor."


def annotate_component(source: str, component_name: str) -> str:
    module = ast.parse(source)
    component = next(node for node in module.body if isinstance(node, ast.ClassDef) and node.name == component_name)
    constructor = next(node for node in component.body if isinstance(node, ast.FunctionDef) and node.name == "__init__")
    arguments = [*constructor.args.posonlyargs, *constructor.args.args, *constructor.args.kwonlyargs]
    declarations = []
    for argument in arguments:
        if argument.arg == "self":
            continue
        if argument.annotation is None:
            raise ValueError(f"Missing generated annotation: {component_name}.{argument.arg}")
        declarations.append(f"        {argument.arg}: {ast.unparse(argument.annotation)}\n")

    if not declarations:
        return source

    block = f"    {MARKER}\n    if typing.TYPE_CHECKING:\n" + "".join(declarations)
    lines = source.splitlines(keepends=True)
    for node in component.body:
        if (
            isinstance(node, ast.If)
            and isinstance(node.test, ast.Attribute)
            and isinstance(node.test.value, ast.Name)
            and node.test.value.id == "typing"
            and node.test.attr == "TYPE_CHECKING"
            and lines[node.lineno - 2].strip() == MARKER
        ):
            if node.end_lineno is None:
                raise ValueError(f"Missing end line for TYPE_CHECKING block in {component_name}")
            lines[node.lineno - 2 : node.end_lineno] = [block]
            return "".join(lines)

    first_line = min(node.lineno for node in [constructor, *constructor.decorator_list])
    lines.insert(first_line - 1, block + "\n")
    return "".join(lines)


def main() -> None:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    dash_prop_typing = __import__("dash_prop_typing")
    dash_prop_typing.write_shared_types_module(PACKAGE)
    metadata = json.loads((PACKAGE / "metadata.json").read_text(encoding="utf-8"))
    for definition in metadata.values():
        name = definition["displayName"]
        path = PACKAGE / f"{name}.py"
        source = path.read_text(encoding="utf-8")
        annotated = annotate_component(source, name)
        if annotated != source:
            path.write_text(annotated, encoding="utf-8")
    (PACKAGE / "py.typed").write_text("", encoding="utf-8")


if __name__ == "__main__":
    main()
