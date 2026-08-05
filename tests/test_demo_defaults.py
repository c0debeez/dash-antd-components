from __future__ import annotations

import ast
from pathlib import Path

EXAMPLES_ROOT = Path(__file__).parents[1] / "docs" / "examples"


def test_examples_do_not_explicitly_initialize_n_clicks_to_zero():
    redundant_initializers = []

    for path in EXAMPLES_ROOT.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            for keyword in node.keywords:
                if keyword.arg == "n_clicks" and isinstance(keyword.value, ast.Constant) and keyword.value.value == 0:
                    redundant_initializers.append(f"{path.relative_to(EXAMPLES_ROOT)}:{keyword.value.lineno}")

    assert redundant_initializers == []
