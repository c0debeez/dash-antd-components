import shutil
import subprocess
from pathlib import Path


def test_chart_tooltip_runtime():
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    assert node is not None
    subprocess.run([node, "--test", "tests/js/chart-tooltip.cjs"], cwd=root, check=True)  # noqa: S603
