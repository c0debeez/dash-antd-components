"""Snapshot matching Ant Design API descriptions for offline bilingual docs."""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ThreadPoolExecutor

from src.config import GENERATED_PATH
from src.utils.catalog import PAGES
from src.utils.docgen import build_api_index
from src.utils.i18n import catalog_messages

from .audit_antd_api import fetch_result, parse_api

OUTPUT_PATH = GENERATED_PATH / "antd-api-descriptions.json"


def fetch_page(page):
    return page, fetch_result(page.key, "zh"), fetch_result(page.key, "en")


def collect(page_keys: set[str] | None = None) -> dict:
    components = build_api_index()["components"]
    pages = [
        page
        for page in PAGES
        if page.category != "extensions"
        and page.key not in {"happy-provider", "style-provider"}
        and (page_keys is None or page.key in page_keys)
    ]
    descriptions = {}
    errors = []
    with ThreadPoolExecutor(max_workers=6) as executor:
        for page, (zh_markdown, zh_error), (en_markdown, en_error) in executor.map(fetch_page, pages):
            if zh_error or en_error or zh_markdown is None or en_markdown is None:
                errors.append({"page": page.key, "zh": zh_error, "en": en_error})
                continue
            zh_props = parse_api(zh_markdown, page.components)
            en_props = parse_api(en_markdown, page.components)
            for name in page.components:
                exposed = {row["property"] for row in components[name]["props"]}
                matched = {}
                for prop in exposed & zh_props[name].keys() & en_props[name].keys():
                    zh = zh_props[name][prop].get("说明", "").strip()
                    en = en_props[name][prop].get("Description", "").strip()
                    if zh and en:
                        matched[prop] = {"zh-cn": zh, "en-us": en}
                if matched:
                    descriptions[name] = dict(sorted(matched.items()))
    return {"descriptions": dict(sorted(descriptions.items())), "errors": errors}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pages", nargs="*", help="Optional documentation slugs")
    parser.add_argument("--write", action="store_true", help="Regenerate the checked-in description snapshot")
    args = parser.parse_args()
    result = collect(set(args.pages) if args.pages else None)
    if result["errors"]:
        raise RuntimeError(f"Official API documents could not be fetched: {result['errors']}")
    descriptions = result["descriptions"]
    rows = sum(map(len, descriptions.values()))
    component_rows = build_api_index()["components"]
    generic = [
        (name, prop)
        for name, props in descriptions.items()
        for prop in props
        if any(row["property"] == prop and row["description"].startswith("Ant Design ") for row in component_rows[name]["props"])
    ]
    zh_catalog = catalog_messages("zh-cn")
    differences = [
        (name, prop)
        for name, props in descriptions.items()
        for prop, text in props.items()
        if zh_catalog.get(f"api.{name}.{prop}") != text["zh-cn"]
    ]
    if args.write:
        if args.pages:
            raise ValueError("--write requires a full audit, not selected pages")
        OUTPUT_PATH.write_text(json.dumps(descriptions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "components": len(descriptions),
                "rows": rows,
                "generic": len(generic),
                "different_zh": len(differences),
                "examples": differences[:30],
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
