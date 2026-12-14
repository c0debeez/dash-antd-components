import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required")
def test_command_palette_interactions():
    root = Path(__file__).resolve().parents[1]
    if not (root / "node_modules" / "typescript").exists():
        pytest.skip("JavaScript development dependencies are required")
    subprocess.run(
        ["node", "--test", "tests/js/command-palette.cjs"], cwd=root, check=True
    )
