"""Export the root docs dependency group for requirements-based Vercel builds."""

from __future__ import annotations

import argparse
from pathlib import Path

import tomllib

DOCS_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = DOCS_ROOT.parent


def requirements_content(project_root: Path = PROJECT_ROOT) -> str:
    project = tomllib.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))
    dependencies = project["dependency-groups"]["docs"]
    if not all(isinstance(dependency, str) for dependency in dependencies):
        raise TypeError("The docs deployment dependency group must contain requirement strings")
    return (
        "# Generated from the root pyproject.toml [dependency-groups].docs.\n"
        "# Run: python docs/scripts/generate_requirements.py\n"
        "-e ..\n" + "\n".join(dependencies) + "\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = DOCS_ROOT / "requirements.txt"
    expected = requirements_content()
    if args.check:
        if not path.is_file() or path.read_text(encoding="utf-8") != expected:
            raise RuntimeError("docs/requirements.txt is stale; run python docs/scripts/generate_requirements.py")
        print("docs/requirements.txt matches the root docs dependency group.")
    else:
        path.write_text(expected, encoding="utf-8")
        print("Updated docs/requirements.txt.")


if __name__ == "__main__":
    main()
