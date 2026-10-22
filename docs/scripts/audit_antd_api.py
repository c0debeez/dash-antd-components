"""Compare generated Dash API rows with Ant Design's online Markdown API tables."""

from __future__ import annotations

import argparse
import ast
import html
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from src.utils.catalog import PAGES, REACT_COMPONENT_NAME_OVERRIDES
from src.utils.docgen import build_api_index

API_URL = "https://ant.design/components/{slug}{suffix}.md"
TABLE_CELL = re.compile(r"(?<!\\)\|")
HEADING = re.compile(r"^(#{2,4})\s+(.+?)(?:\s*\{#.*\})?$")
TAG = re.compile(r"</?[a-z][^>]*>")
MARKDOWN_LINK = re.compile(r"\[([^\]]+)\]\([^)]*\)")


def plain(value: str) -> str:
    unescaped = html.unescape(value)
    return MARKDOWN_LINK.sub(r"\1", TAG.sub("", unescaped)).replace("`", "").replace("\\|", "|").strip()


def cells(line: str) -> list[str]:
    return [plain(cell) for cell in TABLE_CELL.split(line.strip().strip("|"))]


def component_for_heading(heading: str, components: tuple[str, ...]) -> str | None:
    heading = re.sub(r"<Badge[^>]*>.*?</Badge>", "", heading)
    normalized = re.sub(r"[^a-z0-9]", "", heading.casefold())
    if normalized in {"commonapi", "api"} and len(components) == 1:
        return components[0]
    if normalized in {"modalmethod", "modalmethodapi"} and "ModalConfirm" in components:
        return "ModalConfirm"
    if normalized == "treeprops" and "TreeSelect" in components:
        return "TreeSelect"
    if normalized == "treenodeprops" and "TreeSelectNode" in components:
        return "TreeSelectNode"
    for component in components:
        react_name = REACT_COMPONENT_NAME_OVERRIDES.get(component, component)
        for name in (component, react_name):
            token = re.sub(r"[^a-z0-9]", "", name.casefold())
            if normalized in {token, f"{token}api", f"{token}props", f"{token}properties"}:
                return component
    return None


def parse_table(lines: list[str], index: int) -> dict[str, dict[str, str]]:
    header = cells(lines[index])
    prop_heading = next((name for name in ("参数", "属性", "Property") if name in header), None)
    default_heading = "默认值" if "默认值" in header else "Default"
    if prop_heading is None or default_heading not in header or index + 1 >= len(lines):
        return {}
    if not lines[index + 1].startswith("|"):
        return {}
    keys = {
        name: header.index(name)
        for name in (prop_heading, default_heading, "版本", "Version", "说明", "Description")
        if name in header
    }
    global_heading = next((name for name in header if "全局配置" in name), None)
    if global_heading:
        keys["全局配置"] = header.index(global_heading)
    result = {}
    for data_line in lines[index + 2 :]:
        if not data_line.startswith("|"):
            break
        values = cells(data_line)
        if len(values) == len(header):
            prop = values[keys[prop_heading]].strip("~ ")
            if prop:
                result[prop] = {name: values[position] for name, position in keys.items()}
    return result


def parse_api(markdown: str, components: tuple[str, ...]) -> dict[str, dict[str, dict[str, str]]]:
    rows: dict[str, dict[str, dict[str, str]]] = {name: {} for name in components}
    in_api = False
    current = components[0]
    lines = markdown.splitlines()
    for index, line in enumerate(lines):
        heading = HEADING.match(line)
        if heading:
            level, title = heading.groups()
            if level == "##":
                if plain(title).casefold() == "api":
                    in_api = True
                    current = components[0]
                elif in_api:
                    break
            elif in_api:
                current = component_for_heading(plain(title), components)
            continue
        if not in_api or current is None or not line.startswith("|"):
            continue
        rows[current].update(parse_table(lines, index))
    return rows


def fetch_markdown(slug: str, locale: str = "zh") -> str:
    curl = shutil.which("curl")
    if curl is None:
        raise RuntimeError("curl is required to audit Ant Design API docs")
    result = subprocess.run(  # noqa: S603
        [
            curl,
            "-fsSL",
            "--max-time",
            "20",
            "--retry",
            "2",
            "--retry-all-errors",
            API_URL.format(slug=slug, suffix="-cn" if locale == "zh" else ""),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"curl exited {result.returncode}")
    return result.stdout


def fetch_result(slug: str, locale: str = "zh") -> tuple[str | None, str | None]:
    try:
        return fetch_markdown(slug, locale), None
    except RuntimeError as error:
        return None, str(error)


def simple_default(value: str) -> object | None:
    """Parse only unambiguous literals; conditional and prose defaults need review."""
    normalized = value.strip().replace("\\[", "[").replace("\\]", "]")
    if normalized in {"true", "True"}:
        return True
    if normalized in {"false", "False"}:
        return False
    try:
        parsed = ast.literal_eval(normalized)
    except (SyntaxError, ValueError):
        if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", normalized):
            return normalized
        return None
    return parsed if isinstance(parsed, (bool, int, float, str)) else None


def audit_prop(
    report: dict[str, Any], component_name: str, name: str, source: dict[str, str], current: dict[str, str], url: str
) -> None:
    default = source["默认值"]
    if default not in {"", "-", "--", "---", "—"} and current["effective_default"] == "-":
        report["missing_defaults"].append({"component": component_name, "property": name, "official": default, "url": url})
    elif default not in {"", "-", "--", "---", "—"}:
        official_value = simple_default(default)
        current_value = simple_default(current["effective_default"])
        if official_value is not None and current_value is not None and official_value != current_value:
            report["different_simple_defaults"].append(
                {
                    "component": component_name,
                    "property": name,
                    "official": default,
                    "current": current["effective_default"],
                    "url": url,
                }
            )
    global_config = source.get("全局配置", "")
    generic_config = current["global_config"].startswith(
        (
            "ConfigProvider.componentDisabled",
            "ConfigProvider.componentSize",
            "ConfigProvider.virtual",
            "ConfigProvider.variant",
        )
    )
    if global_config in {"×", "✕", "❌"} and current["global_config"] != "-" and not generic_config:
        report["global_config_mismatches"].append(
            {
                "component": component_name,
                "property": name,
                "official": global_config,
                "current": current["global_config"],
                "url": url,
            }
        )
    elif global_config and global_config not in {"×", "✕", "❌", "-"} and current["global_config"] == "-":
        report["global_config_mismatches"].append(
            {"component": component_name, "property": name, "official": global_config, "current": "-", "url": url}
        )


def audit(page_keys: set[str] | None = None) -> dict[str, Any]:
    generated = build_api_index()["components"]
    report: dict[str, Any] = {
        "pages": [],
        "errors": [],
        "missing_defaults": [],
        "different_simple_defaults": [],
        "global_config_mismatches": [],
    }
    pages = [
        page
        for page in PAGES
        if page.category != "extensions"
        and page.key not in {"happy-provider", "style-provider"}
        and (page_keys is None or page.key in page_keys)
    ]
    with ThreadPoolExecutor(max_workers=6) as executor:
        fetched = executor.map(fetch_result, (page.key for page in pages))
        for page, (markdown, error) in zip(pages, fetched, strict=True):
            url = API_URL.format(slug=page.key, suffix="-cn")
            if error is not None or markdown is None:
                report["errors"].append({"page": page.key, "url": url, "error": error})
                continue
            official = parse_api(markdown, page.components)
            report["pages"].append({"page": page.key, "url": url, "official_rows": sum(map(len, official.values()))})
            for component_name, props in official.items():
                dash_props = {row["property"]: row for row in generated[component_name]["props"]}
                for name, source in props.items():
                    current = dash_props.get(name)
                    if current is not None:
                        audit_prop(report, component_name, name, source, current, url)
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", nargs="*", help="Optional documentation slugs, e.g. carousel select")
    args = parser.parse_args()
    print(json.dumps(audit(set(args.pages) if args.pages else None), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
