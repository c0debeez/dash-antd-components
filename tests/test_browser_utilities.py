import shutil
import subprocess
from pathlib import Path


def test_browser_utilities_runtime():
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    assert node is not None
    subprocess.run([node, "--test", "tests/js/browser-utilities.cjs"], cwd=root, check=True)  # noqa: S603
