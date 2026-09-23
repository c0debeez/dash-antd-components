"""Compile and validate documentation gettext catalogs."""

from __future__ import annotations

import argparse
import io
import re
from pathlib import Path
from typing import Any, cast

from babel.messages.catalog import Catalog
from babel.messages.frontend import UpdateCatalog
from babel.messages.mofile import read_mo, write_mo
from babel.messages.pofile import read_po

from ..config import LOCALE_PATH, MARKDOWN_PATH

DOMAIN = "docs"
LOCALE_ROOT = LOCALE_PATH
LOCALES = ("zh_CN", "en_US")
I18N_DIRECTIVE = re.compile(r"<!--\s*i18n:([^>]+?)\s*-->")
CJK_TEXT = re.compile(r"[\u3400-\u9fff]")
ENGLISH_CJK_ALLOWED = {"ui.language_tooltip"}
CHINESE_NON_CJK_ALLOWED = {
    "ui.dash",
    "ui.direction_ltr_tooltip",
    "ui.direction_rtl_tooltip",
    "ui.overview_mcp_agent_label",
    "ui.search_short",
}


def load_po_catalog(path: Path, locale: str | None = None) -> Catalog:
    with path.open(encoding="utf-8") as stream:
        return read_po(stream, locale=locale, domain=DOMAIN, abort_invalid=True)


def catalog_messages(catalog: Catalog) -> dict[str, str | None]:
    return {
        message.id: message.string if isinstance(message.string, str) else None
        for message in catalog
        if message.id and isinstance(message.id, str)
    }


def catalog_path(locale: str, suffix: str) -> Path:
    return LOCALE_ROOT / locale / "LC_MESSAGES" / f"{DOMAIN}.{suffix}"


def compile_catalogs() -> None:
    for locale in LOCALES:
        po_path = catalog_path(locale, "po")
        catalog = load_po_catalog(po_path, locale)
        with catalog_path(locale, "mo").open("wb") as stream:
            write_mo(stream, catalog)


def update_catalogs() -> None:
    """Update each locale PO file from the checked-in POT template."""
    command = cast(Any, UpdateCatalog())
    command.input_file = str(LOCALE_ROOT / f"{DOMAIN}.pot")
    command.output_dir = str(LOCALE_ROOT)
    command.domain = DOMAIN
    command.no_fuzzy_matching = True
    command.ignore_obsolete = True
    command.ensure_finalized()
    command.run()


def compiled_bytes(catalog: Catalog) -> bytes:
    stream = io.BytesIO()
    write_mo(stream, catalog)
    return stream.getvalue()


def mo_messages(path: Path) -> dict[str, str | None]:
    with path.open("rb") as stream:
        return catalog_messages(read_mo(stream))


def validate_locale(
    locale: str,
    template_keys: set[str],
) -> tuple[list[str], dict[str, str | None]]:
    errors: list[str] = []
    po_path = catalog_path(locale, "po")
    mo_path = catalog_path(locale, "mo")
    catalog = load_po_catalog(po_path, locale)
    messages = catalog_messages(catalog)

    differences = (
        ("missing", sorted(template_keys - messages.keys())),
        ("extra", sorted(messages.keys() - template_keys)),
        ("empty", sorted(key for key, value in messages.items() if not value)),
        (
            "fuzzy",
            sorted(str(message.id) for message in catalog if message.id and "fuzzy" in message.flags),
        ),
    )
    errors.extend(f"{locale}: {label} {values}" for label, values in differences if values)
    if catalog.obsolete:
        errors.append(f"{locale}: obsolete {sorted(map(str, catalog.obsolete))}")
    for message, validation_errors in catalog.check():
        errors.extend(f"{locale}:{message.id}: {error}" for error in validation_errors)

    if not mo_path.exists():
        errors.append(f"{locale}: missing compiled catalog {mo_path}")
    elif compiled_bytes(catalog) != mo_path.read_bytes():
        errors.append(f"{locale}: compiled catalog is stale")
    elif set(mo_messages(mo_path)) != template_keys:
        errors.append(f"{locale}: MO message keys differ from POT")
    return errors, messages


def validate_catalogs() -> list[str]:
    errors: list[str] = []
    template = load_po_catalog(LOCALE_ROOT / f"{DOMAIN}.pot")
    template_keys = set(catalog_messages(template))
    locale_messages: dict[str, dict[str, str | None]] = {}

    for locale in LOCALES:
        locale_errors, messages = validate_locale(locale, template_keys)
        errors.extend(locale_errors)
        locale_messages[locale] = messages

    markdown_keys = {
        match.group(1).strip()
        for path in MARKDOWN_PATH.glob("*/*.md")
        for match in I18N_DIRECTIVE.finditer(path.read_text(encoding="utf-8"))
    }
    document_keys = {key for key in template_keys if key.startswith("document.")}
    if markdown_keys != document_keys:
        errors.append(
            "Markdown directives differ from document catalog keys: "
            f"missing={sorted(document_keys - markdown_keys)}, "
            f"extra={sorted(markdown_keys - document_keys)}"
        )

    from ..layouts.registry import DEMOS
    from .catalog import PAGES

    expected_navigation_keys = {
        *(f"page.{page.key}.title" for page in PAGES),
        *(f"demo.{demo_id}.{field}" for demo_id in DEMOS for field in ("title", "description")),
    }
    if missing_navigation_keys := expected_navigation_keys - template_keys:
        errors.append(f"POT is missing current page/demo keys: {sorted(missing_navigation_keys)}")

    english_messages = locale_messages.get("en_US", {})
    untranslated_english = sorted(
        key for key, value in english_messages.items() if value and CJK_TEXT.search(value) and key not in ENGLISH_CJK_ALLOWED
    )
    if untranslated_english:
        errors.append(f"en_US translations still contain CJK text: {untranslated_english}")

    chinese_messages = locale_messages.get("zh_CN", {})
    untranslated_chinese_api = sorted(
        key
        for key, value in chinese_messages.items()
        if key.startswith("api.")
        and value
        and re.search(r"[A-Za-z]{3}", value)
        and not CJK_TEXT.search(value)
        and key not in CHINESE_NON_CJK_ALLOWED
    )
    if untranslated_chinese_api:
        errors.append(f"zh_CN API translations still contain only English text: {untranslated_chinese_api}")

    chinese_content = {value for key, value in locale_messages.get("zh_CN", {}).items() if key.startswith("content.") and value}
    if len(chinese_content) != sum(key.startswith("content.") for key in template_keys):
        errors.append("zh_CN content translations must be unique")
    return errors


def catalog_message_count() -> int:
    """Return the number of messages in the POT template."""
    return len(catalog_messages(load_po_catalog(LOCALE_ROOT / f"{DOMAIN}.pot")))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("update", "compile", "check"))
    args = parser.parse_args()
    if args.command == "update":
        update_catalogs()
        return
    if args.command == "compile":
        compile_catalogs()
        return
    errors = validate_catalogs()
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Validated {catalog_message_count()} messages.")


if __name__ == "__main__":
    main()
