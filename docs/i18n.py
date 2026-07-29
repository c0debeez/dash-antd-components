"""Babel gettext helpers for the documentation application."""

from __future__ import annotations

import copy
import re
from functools import lru_cache
from pathlib import Path

from babel.messages.mofile import read_mo
from babel.support import Translations
from dash.development.base_component import Component

DEFAULT_LOCALE = "zh-cn"
ENGLISH_LOCALE = "en-us"
DOMAIN = "docs"
LOCALE_DIR = Path(__file__).with_name("locales")
LOCALE_NAMES = {
    DEFAULT_LOCALE: "zh_CN",
    ENGLISH_LOCALE: "en_US",
}


def normalize_locale(value) -> str:
    if isinstance(value, dict):
        value = value.get("locale")
    return ENGLISH_LOCALE if value in {ENGLISH_LOCALE, "en_US"} else DEFAULT_LOCALE


@lru_cache(maxsize=None)
def _load_translation(locale: str) -> Translations:
    normalized = normalize_locale(locale)
    translation = Translations.load(
        dirname=LOCALE_DIR,
        locales=[LOCALE_NAMES[normalized]],
        domain=DOMAIN,
    )
    if not isinstance(translation, Translations):
        raise RuntimeError(f"Missing compiled translation catalog for {normalized}")
    return translation


@lru_cache(maxsize=None)
def _catalog_messages(locale: str) -> dict[str, str]:
    normalized = normalize_locale(locale)
    path = LOCALE_DIR / LOCALE_NAMES[normalized] / "LC_MESSAGES" / f"{DOMAIN}.mo"
    with path.open("rb") as stream:
        catalog = read_mo(stream)
    return {
        str(message.id): str(message.string)
        for message in catalog
        if message.id and isinstance(message.id, str) and isinstance(message.string, str)
    }


TRANSLATIONS = {
    locale: _load_translation(locale) for locale in (DEFAULT_LOCALE, ENGLISH_LOCALE)
}


def _gettext(message_id: str, locale=DEFAULT_LOCALE, fallback: str | None = None) -> str:
    normalized = normalize_locale(locale)
    translated = TRANSLATIONS[normalized].gettext(message_id)
    if translated != message_id:
        return translated
    chinese = TRANSLATIONS[DEFAULT_LOCALE].gettext(message_id)
    if chinese != message_id:
        return chinese
    if fallback is not None:
        return fallback
    raise KeyError(f"Missing documentation translation: {message_id!r} ({normalized})")


def text(key: str, locale=DEFAULT_LOCALE) -> str:
    return _gettext(f"ui.{key}", locale)


def category_title(category: str, locale=DEFAULT_LOCALE, chinese_titles=None) -> str:
    del chinese_titles
    return _gettext(f"category.{category}", locale, category)


def page_title(page, locale=DEFAULT_LOCALE) -> str:
    return _gettext(f"page.{page.key}.title", locale, page.title)


def demo_text(demo, locale=DEFAULT_LOCALE) -> tuple[str, str]:
    title = _gettext(f"demo.{demo.id}.title", locale, demo.title)
    description = _gettext(f"demo.{demo.id}.description", locale, demo.description)
    return title, description.rstrip().rstrip("。.")


def component_api_description(
    component_name: str,
    property_name: str,
    fallback: str,
    locale=DEFAULT_LOCALE,
) -> str:
    return _gettext(f"api.{component_name}.{property_name}", locale, fallback)


def button_api_description(property_name: str, fallback: str, locale=DEFAULT_LOCALE) -> str:
    return component_api_description("Button", property_name, fallback, locale)


def document_text(message_id: str, locale=DEFAULT_LOCALE) -> str:
    return _gettext(message_id, locale)


def _messages_with_prefix(locale: str, prefix: str) -> dict[str, str]:
    return {
        key.removeprefix(prefix): value
        for key, value in _catalog_messages(locale).items()
        if key.startswith(prefix)
    }


CONTENT_EN = _messages_with_prefix(ENGLISH_LOCALE, "content.")
DEMO_TEXT_EN = {
    demo_id: (
        _gettext(f"demo.{demo_id}.title", ENGLISH_LOCALE),
        _gettext(f"demo.{demo_id}.description", ENGLISH_LOCALE),
    )
    for demo_id in {
        key.removeprefix("demo.").removesuffix(".title")
        for key in _catalog_messages(ENGLISH_LOCALE)
        if key.startswith("demo.") and key.endswith(".title")
    }
}


def _api_descriptions(component_name: str) -> dict[str, tuple[str, str]]:
    prefix = f"api.{component_name}."
    properties = {
        key.removeprefix(prefix)
        for key in _catalog_messages(DEFAULT_LOCALE)
        if key.startswith(prefix)
    }
    return {
        property_name: (
            _gettext(f"{prefix}{property_name}", DEFAULT_LOCALE),
            _gettext(f"{prefix}{property_name}", ENGLISH_LOCALE),
        )
        for property_name in properties
    }


def _api_group(*component_names: str) -> dict[str, dict[str, tuple[str, str]]]:
    return {name: _api_descriptions(name) for name in component_names}


ANCHOR_API_DESCRIPTIONS = _api_descriptions("Anchor")
BREADCRUMB_API_DESCRIPTIONS = _api_descriptions("Breadcrumb")
DROP_DOWN_API_DESCRIPTIONS = _api_descriptions("Dropdown")
MENU_API_DESCRIPTIONS = _api_group("Menu", "MenuItem", "MenuDivider", "MenuItemGroup", "SubMenu")
PAGINATION_API_DESCRIPTIONS = _api_descriptions("Pagination")
STEPS_API_DESCRIPTIONS = _api_descriptions("Steps")
TABS_API_DESCRIPTIONS = _api_descriptions("Tabs")
TAB_PANE_API_DESCRIPTIONS = _api_descriptions("TabPane")
SKELETON_API_DESCRIPTIONS = _api_group(
    "Skeleton",
    "SkeletonAvatar",
    "SkeletonButton",
    "SkeletonImage",
    "SkeletonInput",
    "SkeletonNode",
)
BUTTON_API_DESCRIPTIONS = _api_descriptions("Button")
FLOAT_BUTTON_API_DESCRIPTIONS = _api_group("FloatButton", "FloatButtonGroup", "BackTop")
ICON_API_DESCRIPTIONS = _api_group("Icon", "IconFont")
TYPOGRAPHY_API_DESCRIPTIONS = _api_group("Typography", "Title", "Text", "Paragraph", "Link")
DIVIDER_API_DESCRIPTIONS = _api_descriptions("Divider")
FLEX_API_DESCRIPTIONS = _api_descriptions("Flex")
GRID_API_DESCRIPTIONS = _api_group("Row", "Col", "GridBreakpoint")
LAYOUT_API_DESCRIPTIONS = _api_group("Layout", "Header", "Sider", "Content", "Footer")
MASONRY_API_DESCRIPTIONS = _api_group("Masonry", "MasonryItem")
SPACE_API_DESCRIPTIONS = _api_group("Space", "CompactSpace", "AddonSpace")
SPLITTER_API_DESCRIPTIONS = _api_group("Splitter", "Panel")
CONFIG_PROVIDER_API_DESCRIPTIONS = _api_descriptions("ConfigProvider")
MARKDOWN_API_DESCRIPTIONS = _api_descriptions("Markdown")

COMPONENT_API_DESCRIPTIONS = {
    "Anchor": ANCHOR_API_DESCRIPTIONS,
    "Breadcrumb": BREADCRUMB_API_DESCRIPTIONS,
    "Dropdown": DROP_DOWN_API_DESCRIPTIONS,
    **MENU_API_DESCRIPTIONS,
    "Pagination": PAGINATION_API_DESCRIPTIONS,
    "Steps": STEPS_API_DESCRIPTIONS,
    "Tabs": TABS_API_DESCRIPTIONS,
    "TabPane": TAB_PANE_API_DESCRIPTIONS,
    **SKELETON_API_DESCRIPTIONS,
    "Button": BUTTON_API_DESCRIPTIONS,
    **FLOAT_BUTTON_API_DESCRIPTIONS,
    **ICON_API_DESCRIPTIONS,
    **TYPOGRAPHY_API_DESCRIPTIONS,
    "Divider": DIVIDER_API_DESCRIPTIONS,
    "Flex": FLEX_API_DESCRIPTIONS,
    **GRID_API_DESCRIPTIONS,
    **LAYOUT_API_DESCRIPTIONS,
    **MASONRY_API_DESCRIPTIONS,
    **SPACE_API_DESCRIPTIONS,
    **SPLITTER_API_DESCRIPTIONS,
    "ConfigProvider": CONFIG_PROVIDER_API_DESCRIPTIONS,
    "Markdown": MARKDOWN_API_DESCRIPTIONS,
}


def localize_source(source: str, locale=DEFAULT_LOCALE) -> str:
    if normalize_locale(locale) != ENGLISH_LOCALE:
        return source
    for chinese in sorted(CONTENT_EN, key=len, reverse=True):
        english = CONTENT_EN[chinese]
        prefix = r"(?<![\u3400-\u9fff])" if re.match(r"[\u3400-\u9fff]", chinese) else ""
        suffix = r"(?![\u3400-\u9fff])" if re.search(r"[\u3400-\u9fff]$", chinese) else ""
        source = re.sub(
            prefix + re.escape(chinese) + suffix,
            lambda _, replacement=english: replacement,
            source,
        )
    return source


def localize_component(value, locale=DEFAULT_LOCALE):
    """Translate known user-facing strings in a freshly-created demo tree."""
    if normalize_locale(locale) != ENGLISH_LOCALE:
        return value
    return _localize_component(copy.deepcopy(value), locale)


def _localize_component(value, locale):
    if isinstance(value, str):
        return CONTENT_EN.get(value, value)
    if isinstance(value, list):
        return [_localize_component(item, locale) for item in value]
    if isinstance(value, tuple):
        return tuple(_localize_component(item, locale) for item in value)
    if isinstance(value, dict):
        return {key: _localize_component(item, locale) for key, item in value.items()}
    if isinstance(value, Component):
        for prop_name in value._prop_names:
            if hasattr(value, prop_name):
                setattr(value, prop_name, _localize_component(getattr(value, prop_name), locale))
    return value
