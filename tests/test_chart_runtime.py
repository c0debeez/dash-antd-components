import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_chart_runtime():
    subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", "tests/js/chart-runtime.cjs"],  # noqa: S607
        cwd=ROOT,
        check=True,
    )
