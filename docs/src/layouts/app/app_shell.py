"""Application shell layout builders."""

from __future__ import annotations

from typing import Any

from dash import html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ...utils.catalog import CATEGORY_ICONS, CATEGORY_TITLES, PAGES, PAGES_BY_KEY
from ...utils.i18n import category_title, normalize_locale, page_title, text
from ...utils.renderer import document_search_index
from .common import HEADER_ICON_CLASS
from .common import data_attributes as _data


def language_switch_icon(locale="zh-cn"):
    english = normalize_locale(locale) == "en-us"
    return dac.Icon(
        html.Div(
            [
                html.Span(
                    "En" if english else "中",
                    className=(
                        "absolute left-0 top-0 z-20 flex h-4 min-w-4 items-center justify-center "
                        "rounded-xs border border-solid border-current bg-white px-0.5 text-[10px] font-medium "
                        "leading-none dark:bg-[#161b22]"
                    ),
                ),
                html.Span(
                    "中" if english else "En",
                    className=(
                        "absolute bottom-0 right-0 z-10 flex h-3 min-w-3.5 items-center justify-center "
                        "border border-solid border-current bg-white px-px text-[8px] font-medium "
                        "rounded-xs leading-none dark:bg-[#161b22]"
                    ),
                ),
            ],
            className="btn-inner relative h-5 w-5",
        ),
        className=HEADER_ICON_CLASS,
        style={"fontSize": 20},
    )


def theme_switch_icon():
    return dac.Icon(
        icon="highlight-outlined",
        className=HEADER_ICON_CLASS,
        style={"fontSize": 16},
    )


def direction_switch_icon(direction="ltr"):
    return dac.Icon(
        icon="swap-outlined",
        className=HEADER_ICON_CLASS,
        style={
            "fontSize": 16,
            "transform": "scaleX(-1)" if direction == "rtl" else "scaleX(1)",
        },
    )


def theme_menu(locale="zh-cn", theme="system", compact=False, happy=False) -> dac.Dropdown.Menu:
    current_theme = theme if theme in {"system", "light", "dark"} else "system"

    def badge(key, selected):
        return dac.Badge(
            id=f"{key}-badge",
            status="processing",
            style={} if selected else {"display": "none"},
        )

    items: tuple[tuple[str, IconName, str], ...] = (
        ("theme-system", "sync-outlined", "system_theme"),
        ("theme-light", "sun-outlined", "light_theme"),
        ("theme-dark", "moon-outlined", "dark_theme"),
    )
    menu_items: list[dac.Dropdown.MenuItems] = [
        {
            "key": key,
            "icon": dac.Icon(icon=icon),
            "label": html.Span(
                [
                    html.Span(text(label_key, locale), className="usage-theme-menu-label-text"),
                    badge(key, key == f"theme-{current_theme}"),
                ],
                className="inline-flex items-center gap-2",
            ),
        }
        for key, icon, label_key in items
    ]
    menu_items.extend(
        [
            {"type": "divider"},
            {
                "key": "theme-compact",
                "icon": dac.Icon(icon="compress-outlined"),
                "label": html.Span(
                    [
                        html.Span(text("compact_theme", locale), className="usage-theme-menu-label-text"),
                        badge("theme-compact", compact),
                    ],
                    className="inline-flex items-center gap-2",
                ),
            },
            {"type": "divider"},
            {
                "key": "theme-happy",
                "icon": dac.Icon(icon="smile-outlined"),
                "label": html.Span(
                    [
                        html.Span(text("happy_theme", locale), className="usage-theme-menu-label-text"),
                        badge("theme-happy", happy),
                    ],
                    className="inline-flex items-center gap-2",
                ),
            },
        ]
    )
    return {
        "style": {"overflowX": "hidden"},
        "items": menu_items,
    }


def sidebar_items(app, locale="zh-cn"):
    def page_item(page):
        descendants = sorted(
            (child for child in PAGES if child.parent == page.key),
            key=lambda child: (child.order, child.key),
        )
        item: dict[str, Any] = {"key": page.key, "label": page_title(page, locale)}
        if descendants:
            item["children"] = [page_item(child) for child in descendants]
        else:
            item["href"] = app.get_relative_path(f"/components/{page.key}")
        return item

    groups = []
    for category in CATEGORY_TITLES:
        pages = sorted((page for page in PAGES if page.category == category), key=lambda item: item.order)
        root_pages = [page for page in pages if page.parent is None]
        if not root_pages:
            continue
        children = [page_item(page) for page in root_pages]
        groups.append(
            {
                "key": f"group-{category}",
                "label": category_title(category, locale, CATEGORY_TITLES),
                "icon": dac.Icon(icon=CATEGORY_ICONS[category]),
                "children": children,
            }
        )
    return [
        {
            "key": "overview",
            "label": text("overview", locale),
            "icon": dac.Icon(icon="dashboard-outlined"),
            "href": app.get_relative_path("/"),
        },
        *groups,
    ]


def sidebar_labels(app) -> dict[str, dict[str, str]]:
    """Build the client-side menu labels from the same catalogs as the initial layout."""

    def collect(items):
        labels = {}
        for item in items:
            labels[item["key"]] = item["label"]
            labels.update(collect(item.get("children", [])))
        return labels

    return {
        locale: {**collect(sidebar_items(app, locale)), "openapi": text("openapi_title", locale)} for locale in ("zh-cn", "en-us")
    }


def chrome_labels() -> dict[str, dict[str, str]]:
    keys = (
        "language_tooltip",
        "search_tooltip",
        "search_placeholder",
        "search_empty",
        "collapse_menu",
        "expand_menu",
        "direction_ltr_tooltip",
        "direction_rtl_tooltip",
        "system_theme",
        "light_theme",
        "dark_theme",
        "compact_theme",
        "happy_theme",
    )
    return {locale: {key: text(key, locale) for key in keys} for locale in ("zh-cn", "en-us")}


def navigation_index(app, *, api_docs_enabled: bool = False) -> dict[str, Any]:
    """Ship compact route and search metadata once for local chrome callbacks."""
    from ...utils.document_urls import DEFAULT_SITE_URL
    from ...utils.seo import seo_navigation_data
    from ..registry import demo_pages

    settings = getattr(getattr(app.server, "state", None), "settings", None)

    keywords = {item["key"]: item["keywords"] for item in document_search_index(app.get_relative_path)}
    return {
        "base": app.get_relative_path("/"),
        "seo": seo_navigation_data(
            str(settings.site_url) if settings else DEFAULT_SITE_URL, settings.site_indexable if settings else True
        ),
        "api_docs_enabled": api_docs_enabled,
        "pages": {page.key: {"parent": page.parent, "category": page.category, "icon": page.icon} for page in PAGES},
        "demos": demo_pages(),
        "categories": [{"key": category, "icon": CATEGORY_ICONS[category]} for category in CATEGORY_TITLES],
        "search": [
            {"key": page.key, "category": category, "keywords": keywords[page.key]}
            for category in CATEGORY_TITLES
            for page in sorted(PAGES, key=lambda item: item.order)
            if page.category == category
        ],
    }


def search_items(app, locale="zh-cn", query="") -> list[dict[str, Any]]:
    normalized_query = query.strip().lower()
    search_index = document_search_index(app.get_relative_path, locale)
    matches = {item["key"]: item for item in search_index if not normalized_query or normalized_query in item["keywords"]}
    groups: list[dict[str, Any]] = []
    for category in CATEGORY_TITLES:
        children = [
            {
                "key": page.key,
                "label": html.Span(
                    page_title(page, locale),
                    **_data(search_key=page.key),
                ),
                "extra": category_title(category, locale, CATEGORY_TITLES),
            }
            for page in sorted(PAGES, key=lambda item: item.order)
            if page.category == category and page.key in matches
        ]
        if children:
            groups.append(
                {
                    "key": f"search-group-{category}",
                    "type": "group",
                    "label": category_title(category, locale, CATEGORY_TITLES),
                    "children": children,
                }
            )
    return groups


def breadcrumb(app, key=None, locale="zh-cn"):
    items = [
        {
            "key": "home",
            "title": dac.Space([dac.Icon(icon="dashboard-outlined"), text("overview", locale)], size="small"),
            "href": app.get_relative_path("/"),
        }
    ]
    if key and key in PAGES_BY_KEY:
        page = PAGES_BY_KEY[key]
        ancestors = []
        cursor = PAGES_BY_KEY.get(page.parent or "")
        while cursor is not None:
            ancestors.append(cursor)
            cursor = PAGES_BY_KEY.get(cursor.parent or "")
        ancestors.reverse()
        items.extend(
            [
                {
                    "key": f"category-{page.category}",
                    "title": dac.Space(
                        [
                            dac.Icon(icon=CATEGORY_ICONS[page.category]),
                            category_title(page.category, locale, CATEGORY_TITLES),
                        ],
                        size="small",
                    ),
                },
                *[
                    {
                        "key": f"page-{ancestor.key}",
                        "title": dac.Space([dac.Icon(icon=ancestor.icon), page_title(ancestor, locale)], size="small"),
                        "href": app.get_relative_path(f"/components/{ancestor.key}"),
                    }
                    for ancestor in ancestors
                ],
                {
                    "key": f"page-{key}",
                    "title": dac.Space([dac.Icon(icon=page.icon), page_title(page, locale)], size="small"),
                },
            ]
        )
        items[0]["className"] = "max-md:hidden"
    return items
