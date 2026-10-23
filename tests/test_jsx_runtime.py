import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_jsx_runtime_uses_dash_host_react():
    result = subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", str(ROOT / "tests/js/jsx-runtime.cjs")],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_generated_development_prop_types_are_valid_javascript():
    result = subprocess.run(  # noqa: S603 - repository-owned test script.
        ["node", "--test", str(ROOT / "tests/js/proptypes.cjs")],  # noqa: S607
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
