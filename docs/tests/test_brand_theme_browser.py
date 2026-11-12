"""Brand text follows the root theme even while provider tokens are stale."""

import base64

import pytest
from src.config import ASSETS_PATH
from src.utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME


@pytest.mark.parametrize("dark", [False, True])
def test_brand_color_does_not_wait_for_provider_tokens(dash_duo, dark):
    stylesheet = (ASSETS_PATH / "css" / "bundle.css").read_text(encoding="utf-8")
    document = f"""<!doctype html>
        <html class="{"dark" if dark else "light"}"><head><style>{stylesheet}</style>
        <style>.ant-typography {{ color: var(--ant-color-text); transition: color .2s; }}</style></head>
        <body><a id="home-link"><span class="ant-typography usage-brand-name">Dash Ant Design</span></a>
        <span id="other-text" class="ant-typography">Other text</span></body></html>"""
    payload = base64.b64encode(document.encode()).decode()
    dash_duo.driver.get(f"data:text/html;base64,{payload}")
    theme = DOCS_DARK_THEME if dark else DOCS_LIGHT_THEME
    token = theme.get("token")
    assert token is not None
    expected = token["colorText"]
    snapshots = dash_duo.driver.execute_script(
        """
        const title = document.querySelector('.usage-brand-name');
        const other = document.getElementById('other-text');
        return arguments[0].map(color => {
            document.documentElement.style.setProperty('--ant-color-text', color);
            const style = getComputedStyle(title);
            return {color: style.color, transition: style.transitionDuration,
                otherTransition: getComputedStyle(other).transitionDuration};
        });
        """,
        ["#24292f", "#e6edf3"],
    )
    # Computed colors are RGB regardless of the authored hex notation.
    expected_rgb = "rgb(" + ", ".join(str(int(expected[index : index + 2], 16)) for index in (1, 3, 5)) + ")"
    assert all(snapshot["color"] == expected_rgb for snapshot in snapshots)
    assert all(snapshot["transition"] == "0s" for snapshot in snapshots)
    assert all(snapshot["otherTransition"] == "0.2s" for snapshot in snapshots)
