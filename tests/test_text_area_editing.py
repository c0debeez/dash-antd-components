import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_text_area_editing_rules():
    subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", str(ROOT / "tests/js/text-area-editing.cjs")],  # noqa: S607
        cwd=ROOT,
        check=True,
    )
