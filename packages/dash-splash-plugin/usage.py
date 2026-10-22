"""Run a gallery showing every loader bundled with the startup plugin."""

from hashlib import sha256
from html import escape
from importlib.resources import files
from typing import get_args

import dash_mantine_components as dmc
from dash import Dash, Input, Output, html
from dash_splash_plugin import get_config, setup
from dash_splash_plugin.plugin import LoaderName

setup(loader="fade-arc")

app = Dash(__name__)

LOADER_NAMES = get_args(LoaderName)
LOADER_ROUTE = f"{app.config.requests_pathname_prefix}_dash-startup-loading"
PREVIEW_COLORS = {
    "default": ("Default", "#1890ff"),
    "green": ("Green", "#52c41a"),
    "red": ("Red", "#f5222d"),
    "orange": ("Orange", "#fa8c16"),
    "purple": ("Purple", "#722ed1"),
}


def loader_preview(name: str, color: str = "default") -> str:
    """Return an isolated document so each loader bundle mounts in its own frame."""

    preview_color = PREVIEW_COLORS.get(color, PREVIEW_COLORS["default"])[1]
    config = get_config()
    size = config.size if config.size is not None else 32
    controls = (
        f"--dash-loading-rate:{config.rate:g};--dash-loading-play-state:{'running' if config.playing else 'paused'};"
    )
    if config.size is not None:
        controls += f"--dash-loading-target-size:{config.size:g};"
    if config.stroke is not None:
        controls += f"--dash-loading-thickness:{config.stroke:g};"
    loader = name
    body = (
        f'<main class="preview"><span class="loader" data-dash-loading-ui="{escape(loader, quote=True)}" '
        'data-dash-loading-text="Loading"></span></main>'
    )
    resource = files("dash_splash_plugin").joinpath(f"resources/loading-ui/{loader}.js")
    revision = sha256(resource.read_bytes()).hexdigest()[:12]
    script = (
        f'<script async src="{escape(LOADER_ROUTE, quote=True)}/{escape(loader, quote=True)}.js?v={revision}"></script>'
    )

    return f"""<!doctype html>
<html><head><meta charset="utf-8"><style>
    * {{ box-sizing: border-box; }}
    html, body {{ width: 100%; height: 100%; margin: 0; }}
    body {{ display: grid; place-items: center; color: {preview_color}; font-family: sans-serif; }}
    .preview {{ display: grid; place-items: center; width: 100%; height: 100%; }}
    .loader {{ display: grid; place-items: center; width: auto; height: auto; }}
</style></head><body style="{controls}--preview-size:{size:g}px">{body}{script}</body></html>"""


app.layout = dmc.MantineProvider(
    html.Main(
        [
            html.Header(
                [
                    html.H1("Dash Splash Plugin"),
                    html.P(
                        f"Preview all {len(LOADER_NAMES)} loader choices with shared size, color, rate and playing settings."
                    ),
                    html.Div(
                        [
                            dmc.Text(
                                "Dash Splash Plugin renders a loading animation while a Dash app's initial page loads, "
                                "then hides it when the page is ready.",
                                size="sm",
                                mb="sm",
                            ),
                            dmc.CodeHighlight(
                                language="python",
                                code="""from dash_splash_plugin import setup

setup(loader="fade-arc", color="#1890ff", size=32, rate=1.0)""",
                                className="usage-code",
                            ),
                            dmc.Text(
                                "setup() configures the startup overlay. Options: loader/text choose the animation and its text; "
                                "color/dark_color and text_color/dark_text_color set light/dark colors; size/stroke/font_size "
                                "control geometry and text; rate/playing control animation; background/dark_background, "
                                "aria_label, z_index and enabled control the overlay; custom_loader_html replaces the loader.",
                                size="sm",
                                c="dimmed",
                                mt="sm",
                                className="api-description",
                            ),
                            dmc.Select(
                                id="loader-color",
                                label="Preview color",
                                data=[{"label": label, "value": key} for key, (label, _) in PREVIEW_COLORS.items()],
                                value="default",
                                clearable=False,
                                searchable=False,
                                allowDeselect=False,
                                w=280,
                                mt="md",
                            ),
                        ],
                        className="gallery-controls",
                        style={"width": "100%", "maxWidth": 520, "minWidth": 0},
                    ),
                ],
                className="gallery-header",
            ),
            html.Section(
                [
                    html.Article(
                        [
                            html.H2(name),
                            html.Iframe(
                                id=f"loader-preview-{name}",
                                srcDoc=loader_preview(name),
                                title=f"{name} loader preview",
                                className="loader-frame",
                            ),
                        ],
                        className="loader-card",
                    )
                    for name in LOADER_NAMES
                ],
                className="loader-grid",
            ),
        ],
        className="gallery",
    )
)


@app.callback(
    [Output(f"loader-preview-{name}", "srcDoc") for name in LOADER_NAMES],
    Input("loader-color", "value"),
    prevent_initial_call=True,
)
def update_preview_colors(color: str) -> list[str]:
    """Remount every isolated preview with the selected foreground color."""
    return [loader_preview(name, color) for name in LOADER_NAMES]


app.index_string = app.index_string.replace(
    "</head>",
    """<style>
        body { margin: 0; background: #f5f7fa; color: #1f2937; }
        .gallery { box-sizing: border-box; width: 100%; max-width: 1280px; margin: 0 auto; padding: 32px 24px 48px; }
        .gallery-header { min-width: 0; margin-bottom: 24px; }
        .gallery-header h1 { margin: 0 0 8px; font-size: 28px; overflow-wrap: anywhere; }
        .gallery-header p { margin: 0; color: #667085; overflow-wrap: anywhere; }
        .gallery-controls { min-width: 0; margin-top: 20px; }
        .gallery-controls .usage-code { max-width: 100%; min-width: 0; }
        .gallery-controls .usage-code pre { max-width: 100%; white-space: pre-wrap; overflow-wrap: anywhere; }
        .gallery-controls .mantine-Text-root { white-space: nowrap; }
        .gallery-controls .api-description { display: block; max-width: 100%; white-space: normal; overflow-wrap: anywhere; }
        .gallery-controls label { display: block; margin-bottom: 8px; font-size: 14px; }
        .loader-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(220px, 100%), 1fr)); gap: 16px; }
        .loader-card { min-width: 0; overflow: hidden; border: 1px solid #e4e7ec; border-radius: 10px; background: white; }
        .loader-card h2 { margin: 0; padding: 12px 16px; border-bottom: 1px solid #eaecf0; font: 600 14px/20px sans-serif; }
        .loader-frame { display: block; width: 100%; height: 150px; border: 0; }
    </style></head>""",
)


if __name__ == "__main__":
    app.run(debug=True, port=5001)
