import re

from docs.src.callbacks.extensions.s2 import _linked_chart_options, _linked_sales, pivot_data
from docs.src.layouts.extensions.g2.layout import DEMOS as G2_DEMOS
from docs.src.layouts.extensions.infographic.layout import DEMOS as INFOGRAPHIC_DEMOS
from docs.src.layouts.extensions.s2.layout import DEMOS as S2_DEMOS

CHINESE = re.compile(r"[\u3400-\u9fff]")
VISUALIZATION_DEMOS = (*INFOGRAPHIC_DEMOS, *S2_DEMOS, *G2_DEMOS)


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif hasattr(value, "to_plotly_json"):
        yield from _strings(value.to_plotly_json().get("props", {}))


def _assert_english(value):
    residuals = sorted({text for text in _strings(value) if CHINESE.search(text)})
    assert not residuals


def test_visualization_demo_content_is_fully_localized_to_english():
    for demo in VISUALIZATION_DEMOS:
        _assert_english(demo.title_for("en-us"))
        _assert_english(demo.description_for("en-us"))
        _assert_english(demo.layout_for("en-us"))
        _assert_english(demo.python_source_for("en-us"))


def test_visualization_callback_data_follows_english_locale():
    _assert_english(pivot_data(locale="en-us"))

    linked_data, title = _linked_sales({"rowQuery": {"province": "Zhejiang"}}, "en-us")
    _assert_english(linked_data)
    _assert_english(title)
    _assert_english(_linked_chart_options(linked_data, "en-us"))
