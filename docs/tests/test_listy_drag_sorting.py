import subprocess
from pathlib import Path


def test_listy_clientside_sorting():
    script = Path(__file__).parent / "js/listy-drag-sorting.cjs"
    subprocess.run(["node", str(script)], check=True, capture_output=True, text=True)  # noqa: S603, S607
