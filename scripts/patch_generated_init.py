"""Register JavaScript chunks that are not tied to a lazy Dash component."""

import re
from pathlib import Path


TARGET = Path(__file__).parents[1] / "dash_antd_components" / "__init__.py"
ASYNC_RESOURCES = re.compile(r"async_resources = \[(?P<body>.*?)\]\n", re.DOTALL)
SHARED_CHUNKS = re.compile(r"shared_chunks = \[[^\]]*\]")


def main() -> None:
    source = TARGET.read_text(encoding="utf-8")
    resources = ASYNC_RESOURCES.search(source)
    if resources is None or SHARED_CHUNKS.search(source) is None:
        raise RuntimeError(f"Could not find generated chunk markers in {TARGET}")

    locale_is_registered = re.search(r"['\"]locale['\"]", resources.group("body"))
    replacement = "shared_chunks = []" if locale_is_registered else "shared_chunks = ['async-locale']"
    TARGET.write_text(SHARED_CHUNKS.sub(replacement, source, count=1), encoding="utf-8")


if __name__ == "__main__":
    main()
