import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("environment", [{}, {"development": True}, {"development": "true"}])
def test_webpack_builds_do_not_reuse_cached_modules(environment):
    result = subprocess.run(  # noqa: S603 - repository-owned config and fixed test inputs.
        [  # noqa: S607
            "node",
            "-e",
            "const config = require('./webpack.config.js')(JSON.parse(process.argv[1])); "
            "require('node:assert/strict').equal(config.cache, false);",
            json.dumps(environment),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
