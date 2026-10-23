"""Documentation examples fill the shortest column with left-first ties."""

from pathlib import Path
from types import SimpleNamespace

from dash import Dash, html
from selenium.webdriver.support.ui import WebDriverWait
from src.utils.renderer import demo_grid


def test_demo_masonry_fills_gaps_and_tracks_content_resize(dash_duo):
    heights = [200, 100, 80, 120, 90]
    entries = [
        (
            SimpleNamespace(id=f"example-{index}"),
            html.Div(f"Example {index}", id=f"example-{index}", style={"height": height}),
        )
        for index, height in enumerate(heights)
    ]
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src/assets"))
    app.layout = html.Div(demo_grid(entries), style={"maxWidth": 1100, "margin": "0 auto"})
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1600, 1000)
    dash_duo.wait_for_element("#example-4", timeout=30)
    wait = WebDriverWait(dash_duo.driver, 15)

    measure = """return Array.from({length: 5}, (_, index) => {
        const rect = document.getElementById('example-' + index).getBoundingClientRect();
        return {x: rect.x, y: rect.y, width: rect.width, height: rect.height};
    });"""

    def positioned(columns, tops):
        rects = dash_duo.driver.execute_script(measure)
        left = rects[0]["x"]
        top = rects[0]["y"]
        return all(
            abs(rect["y"] - top - y) < 1 and (abs(rect["x"] - left) < 1) == (column == 0)
            for rect, column, y in zip(rects, columns, tops, strict=True)
        )

    # The third card fills the shorter right column; the next tie is placed on the left.
    wait.until(lambda _driver: positioned([0, 1, 1, 0, 1], [0, 0, 120, 220, 220]))
    dash_duo.driver.execute_script("document.getElementById('example-0').style.height = '300px';")
    wait.until(lambda _driver: positioned([0, 1, 1, 1, 0], [0, 0, 120, 220, 320]))
    dash_duo.driver.set_window_size(430, 1000)
    wait.until(lambda _driver: positioned([0, 0, 0, 0, 0], [0, 320, 440, 540, 680]))
    assert dash_duo.driver.execute_script("return document.documentElement.scrollWidth <= innerWidth;")
    assert dash_duo.get_logs() == []
