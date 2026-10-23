import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_picker_values_round_trip_across_locales():
    subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", str(ROOT / "tests/js/picker-values.cjs")],  # noqa: S607
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
