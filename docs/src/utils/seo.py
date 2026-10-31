"""Search metadata and progressive HTML generated from the documentation catalogs."""

from __future__ import annotations

import json
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

from markdown_it import MarkdownIt

from ..layouts.registry import DEMO_DIRECTIVE
from .catalog import CATEGORY_TITLES, PAGES, PAGES_BY_KEY
from .document_urls import LOCALES, localized_document_path
from .i18n import category_title, component_api_description, page_title, text, translate
from .renderer import DIRECTIVE, api_index, load_document, localize_markdown, without_prose_heading

MARKDOWN = MarkdownIt("commonmark", {"html": False}).enable("table")
SITEMAP_NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
XHTML_NS = "http://www.w3.org/1999/xhtml"
ET.register_namespace("", SITEMAP_NS)
ET.register_namespace("xhtml", XHTML_NS)


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data):
        self.parts.append(data)


def markdown_plain_text(value: str) -> str:
    parser = PlainText()
    parser.feed(MARKDOWN.render(value))
    return " ".join(" ".join(parser.parts).split())


@lru_cache(maxsize=256)
def localized_prose(key: str, locale: str) -> str:
    _, markdown = load_document(key)
    localized = localize_markdown(markdown, locale)
    tokens = MARKDOWN.parse(localized)
    if tokens and tokens[0].type == "heading_open" and tokens[0].tag == "h1":
        localized = without_prose_heading(localized)
    return DIRECTIVE.sub("", localized)


@lru_cache(maxsize=256)
def page_metadata(key: str | None, locale: str) -> dict[str, str]:
    if key is None:
        return {
            "title": "Dash Ant Design | " + text("overview", locale),
            "heading": "Dash Ant Design",
            "description": markdown_plain_text(text("overview_description", locale)),
        }
    page = PAGES_BY_KEY[key]
    tokens = MARKDOWN.parse(localized_prose(key, locale))
    paragraphs = [
        token.content
        for index, token in enumerate(tokens)
        if token.type == "inline" and index and tokens[index - 1].type == "paragraph_open"
    ]
    description = markdown_plain_text(paragraphs[0]) if paragraphs else page_title(page, locale)
    return {
        "title": f"{page_title(page, locale)} | Dash Ant Design",
        "heading": page_title(page, locale),
        "description": description[:200],
    }


def seo_navigation_data(site_url: str, indexable: bool) -> dict:
    return {
        "site_url": site_url.rstrip("/"),
        "indexable": indexable,
        "pages": {
            locale: {"overview": page_metadata(None, locale), **{page.key: page_metadata(page.key, locale) for page in PAGES}}
            for locale in LOCALES
        },
    }


def json_script(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c").replace("&", "\\u0026")


def metadata_html(key: str | None, locale: str, site_url: str, prefix: str, *, indexable: bool) -> str:
    metadata = page_metadata(key, locale)
    path = f"/components/{key}" if key else "/"
    canonical = site_url.rstrip("/") + localized_document_path(path, locale, prefix)
    alternate_links = []
    for language in (*LOCALES, "x-default"):
        target_locale = "zh-cn" if language == "x-default" else language
        target = site_url.rstrip("/") + localized_document_path(path, target_locale, prefix)
        alternate_links.append(f'<link rel="alternate" hreflang="{language}" href="{escape(target, quote=True)}">')
    alternates = "".join(alternate_links)
    breadcrumbs = [
        {
            "@type": "ListItem",
            "position": 1,
            "name": text("overview", locale),
            "item": site_url.rstrip("/") + localized_document_path("/", locale, prefix),
        }
    ]
    if key:
        breadcrumbs.append({"@type": "ListItem", "position": 2, "name": metadata["heading"], "item": canonical})
    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "@id": site_url.rstrip("/") + "/#website",
                "url": site_url.rstrip("/") + "/",
                "name": "Dash Ant Design",
            },
            {
                "@type": "WebPage",
                "@id": canonical,
                "url": canonical,
                "name": metadata["title"],
                "description": metadata["description"],
                "inLanguage": locale,
                "isPartOf": {"@id": site_url.rstrip("/") + "/#website"},
                "breadcrumb": {"@id": canonical + "#breadcrumb"},
            },
            {"@type": "BreadcrumbList", "@id": canonical + "#breadcrumb", "itemListElement": breadcrumbs},
        ],
    }
    return (
        f'<meta name="description" content="{escape(metadata["description"], quote=True)}">'
        f'<meta name="robots" content="{"index,follow" if indexable else "noindex,follow"}">'
        f'<link rel="canonical" href="{escape(canonical, quote=True)}">{alternates}'
        f'<meta property="og:type" content="website"><meta property="og:site_name" content="Dash Ant Design">'
        f'<meta property="og:title" content="{escape(metadata["title"], quote=True)}">'
        f'<meta property="og:description" content="{escape(metadata["description"], quote=True)}">'
        f'<meta property="og:url" content="{escape(canonical, quote=True)}">'
        f'<meta property="og:locale" content="{"en_US" if locale == "en-us" else "zh_CN"}">'
        f'<meta name="twitter:card" content="summary">'
        f'<script type="application/ld+json" id="docs-structured-data">{json_script(data)}</script>'
    )


@lru_cache(maxsize=256)
def document_html(key: str | None, locale: str, prefix: str) -> str:
    path = f"/components/{key}" if key else "/"
    languages = " ".join(
        f'<a hreflang="{language}" href="{escape(localized_document_path(path, language, prefix))}">{language}</a>'
        for language in LOCALES
    )
    navigation = []
    for category in CATEGORY_TITLES:
        links = "".join(
            f'<li><a href="{escape(localized_document_path(f"/components/{page.key}", locale, prefix))}">'
            f"{escape(page_title(page, locale))}</a></li>"
            for page in PAGES
            if page.category == category
        )
        if links:
            navigation.append(f"<details><summary>{escape(category_title(category, locale))}</summary><ul>{links}</ul></details>")
    metadata = page_metadata(key, locale)
    if key is None:
        from ..layouts.app.overview import OVERVIEW_APP_CODE

        sections = "".join(
            f"<h2>{escape(text(title, locale))}</h2><p>{escape(text(description, locale))}</p>"
            for title, description in (
                ("overview_requirements", "overview_requirements_description"),
                ("overview_install", "overview_install_description"),
                ("overview_quick_start", "overview_quick_start_description"),
            )
        )
        body = (
            f"<p>{escape(metadata['description'])}</p>{sections}"
            f"<pre><code>pip install dash-ant-design</code></pre><pre><code>{escape(OVERVIEW_APP_CODE)}</code></pre>"
        )
    else:
        _, markdown = load_document(key)
        body = MARKDOWN.render(localized_prose(key, locale))
        summaries = []
        for demo_id in DEMO_DIRECTIVE.findall(markdown):
            demo_id = demo_id.strip()
            title = translate(f"demo.{demo_id}.title", locale, demo_id)
            description = translate(f"demo.{demo_id}.description", locale, "")
            summaries.append(
                f'<section><h3><a href="{escape(localized_document_path(f"/examples/{demo_id}", locale, prefix))}">'
                f"{escape(title)}</a></h3><p>{escape(description)}</p></section>"
            )
        body += f"<h2>{escape(text('open_demo', locale))}</h2>" + "".join(summaries) if summaries else ""
        for component in PAGES_BY_KEY[key].components:
            definition = api_index().get(component)
            if definition is None:
                continue
            rows = "".join(
                f'<tr><th scope="row"><code>{escape(prop["property"])}</code></th>'
                f"<td>{escape(component_api_description(component, prop['property'], prop.get('description', ''), locale))}</td>"
                f"<td><code>{escape(str(prop.get('python_type', '')))}</code></td>"
                f"<td>{escape(str(prop.get('effective_default', '')))}</td></tr>"
                for prop in definition["props"]
            )
            headers = "".join(
                f'<th scope="col">{escape(text(name, locale))}</th>' for name in ("property", "description", "type", "default")
            )
            body += (
                f'<h2>{escape(component)} API</h2><div class="seo-table"><table>'
                f"<thead><tr>{headers}</tr></thead><tbody>{rows}</tbody></table></div>"
            )
    return (
        f'<div class="seo-document" lang="{locale}"><nav>{languages}'
        f'<a href="{escape(localized_document_path("/", locale, prefix))}">Dash Ant Design</a>{"".join(navigation)}</nav>'
        f"<main><h1>{escape(metadata['heading'])}</h1>{body}</main></div>"
    )


@lru_cache(maxsize=16)
def sitemap_xml(site_url: str, prefix: str = "") -> bytes:
    root = ET.Element(f"{{{SITEMAP_NS}}}urlset")
    for path in ("/", *(f"/components/{page.key}" for page in PAGES)):
        for locale in LOCALES:
            url = ET.SubElement(root, f"{{{SITEMAP_NS}}}url")
            ET.SubElement(url, f"{{{SITEMAP_NS}}}loc").text = site_url.rstrip("/") + localized_document_path(path, locale, prefix)
            for language in (*LOCALES, "x-default"):
                ET.SubElement(
                    url,
                    f"{{{XHTML_NS}}}link",
                    {
                        "rel": "alternate",
                        "hreflang": language,
                        "href": site_url.rstrip("/")
                        + localized_document_path(path, "zh-cn" if language == "x-default" else language, prefix),
                    },
                )
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)
