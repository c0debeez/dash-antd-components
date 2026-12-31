"""Exercise component adapters against React and Ant Design in Node."""

import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize(
    "suite",
    ["count-up", "data-display-callbacks", "feedback-regressions", "link-and-layout", "selection-events"],
)
def test_component_regressions(suite):
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    if not node or not (root / "node_modules" / "typescript").exists():
        pytest.skip("Node.js and JavaScript development dependencies are required")
    subprocess.run([node, "--test", f"tests/js/{suite}.cjs"], cwd=root, check=True)  # noqa: S603
