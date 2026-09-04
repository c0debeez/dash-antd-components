from __future__ import annotations

import os
import tempfile
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_FONT = PROJECT_ROOT / "docs" / "src" / "resources" / "fonts" / "alibaba-sans.woff2"
OUTPUT_FONT = PROJECT_ROOT / "docs" / "src" / "assets" / "fonts" / "alibaba-sans.woff2"

TEXT_ROOTS = (
    PROJECT_ROOT / "docs",
    PROJECT_ROOT / "src",
    PROJECT_ROOT / "dash_antd_components",
)
ROOT_TEXT_FILES = (PROJECT_ROOT / "README.md",)
TEXT_SUFFIXES = {
    ".css",
    ".html",
    ".js",
    ".json",
    ".md",
    ".po",
    ".pot",
    ".py",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}
EXCLUDED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
}

# Keep printable ASCII and Latin-1 even when a character is not currently in
# the docs. This covers names, URLs, keyboard input, and western-language text
# without falling through to another font.
BASE_CHARACTERS = "".join(chr(codepoint) for codepoint in range(0x20, 0x100))


def iter_text_files() -> list[Path]:
    files = [path for path in ROOT_TEXT_FILES if path.is_file()]
    for root in TEXT_ROOTS:
        for current_root, directories, filenames in os.walk(root):
            directories[:] = [name for name in directories if name not in EXCLUDED_DIRECTORIES]
            current_path = Path(current_root)
            for filename in filenames:
                path = current_path / filename
                if path.suffix.lower() in TEXT_SUFFIXES:
                    files.append(path)
    return sorted(set(files))


def collect_characters() -> tuple[str, int]:
    characters = set(BASE_CHARACTERS)
    files = iter_text_files()
    for path in files:
        characters.update(path.read_text(encoding="utf-8", errors="ignore"))
    characters.discard("\x00")
    return "".join(sorted(characters)), len(files)


def unicode_codepoints(font_path: Path) -> set[int]:
    with TTFont(font_path, lazy=True) as font:
        return {codepoint for table in font["cmap"].tables if table.isUnicode() for codepoint in table.cmap}


def build_subset() -> None:
    if not SOURCE_FONT.is_file():
        raise FileNotFoundError(f"Full font source not found: {SOURCE_FONT}")

    characters, file_count = collect_characters()
    available = unicode_codepoints(SOURCE_FONT)
    supported_characters = "".join(character for character in characters if ord(character) in available)
    unsupported_count = len(characters) - len(supported_characters)

    OUTPUT_FONT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".dac-font-subset-", dir=OUTPUT_FONT.parent) as temporary_directory:
        temporary_path = Path(temporary_directory)
        text_path = temporary_path / "characters.txt"
        output_path = temporary_path / OUTPUT_FONT.name
        text_path.write_text(supported_characters, encoding="utf-8")

        subset.main(
            [
                str(SOURCE_FONT),
                f"--text-file={text_path}",
                f"--output-file={output_path}",
                "--flavor=woff2",
                "--notdef-outline",
            ]
        )

        output_codepoints = unicode_codepoints(output_path)
        required_codepoints = {ord(character) for character in supported_characters}
        missing = required_codepoints - output_codepoints
        if missing:
            preview = ", ".join(f"U+{codepoint:04X}" for codepoint in sorted(missing)[:10])
            raise RuntimeError(f"Generated font is missing required characters: {preview}")
        output_path.replace(OUTPUT_FONT)

    print(
        f"Subsetted {SOURCE_FONT.name} from {SOURCE_FONT.stat().st_size:,} to "
        f"{OUTPUT_FONT.stat().st_size:,} bytes using {len(supported_characters):,} characters "
        f"from {file_count:,} files ({unsupported_count:,} source characters unsupported by the original font)."
    )


if __name__ == "__main__":
    build_subset()
