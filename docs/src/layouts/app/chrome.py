"""Navigation chrome layout builders."""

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


def _language_switch_icon(locale="zh-cn"):
    english = normalize_locale(locale) == "en-us"
    return dac.Icon(
        html.Div(
            [
                html.Span(
                    "En" if english else "中",
                    className=(
                        "absolute left-0 top-0 z-20 flex h-4 min-w-4 items-center justify-center "
                        "border border-solid border-black bg-black px-0.5 text-[10px] font-semibold "
                        "leading-none text-white dark:border-white dark:bg-white dark:text-black"
                    ),
                ),
                html.Span(
                    "中" if english else "En",
                    className=(
                        "absolute bottom-0 right-0 z-10 flex h-3 min-w-3.5 items-center justify-center "
                        "border border-solid border-current bg-white px-px text-[8px] font-medium "
                        "leading-none dark:bg-[#141414]"
                    ),
                ),
            ],
            className="btn-inner relative h-5 w-5",
        ),
        className=HEADER_ICON_CLASS,
        style={"fontSize": 20},
    )


def _theme_switch_icon():
    return dac.Icon(
        icon="highlight-outlined",
        className=HEADER_ICON_CLASS,
        style={"fontSize": 16},
    )


def _direction_switch_icon(direction="ltr"):
    return dac.Icon(
        icon="swap-outlined",
        className=HEADER_ICON_CLASS,
        style={
            "fontSize": 16,
            "transform": "scaleX(-1)" if direction == "rtl" else "scaleX(1)",
        },
    )


def _theme_menu(locale="zh-cn", theme="system", compact=False, happy=False):
    current_theme = theme if theme in {"system", "light", "dark"} else "system"
    items: tuple[tuple[str, IconName, str], ...] = (
        ("theme-system", "sync-outlined", "system_theme"),
        ("theme-light", "sun-outlined", "light_theme"),
        ("theme-dark", "moon-outlined", "dark_theme"),
    )
    menu_items = [
        {
            "key": key,
            "icon": dac.Icon(icon=icon),
            "label": html.Span(
                [
                    html.Span(text(label_key, locale), className="usage-theme-menu-label-text"),
                    dac.Badge(status="processing") if key == f"theme-{current_theme}" else None,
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
                        dac.Badge(status="processing") if compact else None,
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
                        dac.Badge(status="processing") if happy else None,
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


def _sidebar_items(app, locale="zh-cn"):
    groups = []
    for category in CATEGORY_TITLES:
        pages = sorted((page for page in PAGES if page.category == category), key=lambda item: item.order)
        root_pages = [page for page in pages if page.parent is None]
        children = [
            {
                "key": page.key,
                "label": page_title(page, locale),
                "href": app.get_relative_path(f"/components/{page.key}"),
            }
            for page in root_pages
        ]
        if category == "extensions":
            subgroup_labels: dict[str, tuple[str, str, IconName]] = {
                "antv": ("AntV 可视化", "AntV Visualization", "bar-chart-outlined"),
                "content": ("内容渲染", "Content", "file-text-outlined"),
                "communication": ("实时通信", "Real-time Communication", "cloud-sync-outlined"),
                "tools": ("交互工具", "Tools", "tool-outlined"),
            }
            children = [
                {
                    "key": f"group-extensions-{subgroup}",
                    "label": labels[0] if locale == "zh-cn" else labels[1],
                    "icon": dac.Icon(icon=labels[2]),
                    "children": [item for item, page in zip(children, root_pages, strict=True) if page.subgroup == subgroup],
                }
                for subgroup, labels in subgroup_labels.items()
            ]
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


def _search_items(app, locale="zh-cn", query="") -> list[dict[str, Any]]:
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


def _breadcrumb(app, key=None, locale="zh-cn"):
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
