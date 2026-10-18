import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("script", ["conversion-performance.cjs", "dash-events.cjs"])
def test_conversion_contracts(script):
    node = shutil.which("node")
    assert node
    subprocess.run(  # noqa: S603 -- filenames are fixed by the parametrization above.
        [node, str(ROOT / "tests/js" / script)], cwd=ROOT, check=True, capture_output=True, text=True
    )
