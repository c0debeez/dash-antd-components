"""Per-request Dash HTML and search discovery endpoints."""

import os
from html import escape

from dash import Dash
from fastapi import FastAPI
from starlette.responses import Response

from ..utils.catalog import PAGES_BY_KEY
from ..utils.document_urls import LOCALES, split_document_path
from ..utils.seo import document_html, json_script, metadata_html, page_metadata, sitemap_xml


class DocumentationDash(Dash):
    def interpolate_index(self, metas="", title="", css="", config="", scripts="", app_entry="", favicon="", renderer=""):
        kwargs = {
            "metas": metas,
            "title": title,
            "css": css,
            "config": config,
            "scripts": scripts,
            "app_entry": app_entry,
            "favicon": favicon,
            "renderer": renderer,
        }
        request = self.backend.request_adapter()
        prefix = self.config.routes_pathname_prefix.rstrip("/")
        explicit_locale, relative = split_document_path(request.path, prefix)
        locale = explicit_locale or "zh-cn"
        parts = relative.strip("/").split("/")
        key = parts[1] if len(parts) == 2 and parts[0] == "components" and parts[1] in PAGES_BY_KEY else None
        indexable_page = relative == "/" or (key is not None and relative.rstrip("/") == f"/components/{key}")
        settings = self.server.state.settings
        site_url = str(settings.site_url).rstrip("/")
        indexable = settings.site_indexable and os.environ.get("VERCEL_ENV") not in {"preview", "development"}
        site_config = {"prefix": prefix, "site_url": site_url, "indexable": indexable, "locale": explicit_locale}
        kwargs["metas"] = (
            kwargs.get("metas", "") + f'<script type="application/json" id="docs-site-config">{json_script(site_config)}</script>'
        )
        if indexable_page:
            kwargs["title"] = escape(page_metadata(key, locale)["title"])
            kwargs["metas"] = kwargs.get("metas", "") + metadata_html(key, locale, site_url, prefix, indexable=indexable)
            # React replaces this visible, same-source fallback when it mounts; no bot-specific HTML.
            kwargs["app_entry"] = f'<div id="react-entry-point">{document_html(key, locale, prefix)}</div>'
        else:
            kwargs["metas"] = kwargs.get("metas", "") + '<meta name="robots" content="noindex,follow">'
        if settings.google_site_verification:
            kwargs["metas"] += (
                f'<meta name="google-site-verification" content="{escape(settings.google_site_verification, quote=True)}">'
            )
        return super().interpolate_index(**kwargs).replace("<html class=", f'<html lang="{locale}" class=', 1)


def register_seo(app: FastAPI) -> None:
    @app.get("/robots.txt", include_in_schema=False)
    async def robots() -> Response:
        settings = app.state.settings
        enabled = settings.site_indexable and os.environ.get("VERCEL_ENV") not in {"preview", "development"}
        body = "User-agent: *\n" + ("Allow: /\n" if enabled else "Disallow: /\n")
        body += f"Sitemap: {str(settings.site_url).rstrip('/')}/sitemap.xml\n"
        return Response(body, media_type="text/plain", headers={"Cache-Control": "public, max-age=3600"})

    @app.get("/sitemap.xml", include_in_schema=False)
    async def sitemap() -> Response:
        prefix = app.state.dash.config.routes_pathname_prefix.rstrip("/")
        return Response(
            sitemap_xml(str(app.state.settings.site_url), prefix),
            media_type="application/xml",
            headers={"Cache-Control": "public, max-age=3600"},
        )


def localized_page_paths(paths: frozenset[str], prefix: str) -> frozenset[str]:
    return paths | frozenset(f"{prefix}/{locale}{path[len(prefix) :] or '/'}" for path in paths for locale in LOCALES)
