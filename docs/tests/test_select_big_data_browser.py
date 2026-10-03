from dash import Dash, Input, Output, html
from src.callbacks.data_entry.select import BIG_DATA_CALLBACK_JS
from src.layouts.data_entry.select.layout import big_data


def test_select_generates_and_searches_all_options_in_browser(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div([big_data(), html.Pre(id="big-data-value")])
    app.clientside_callback(
        BIG_DATA_CALLBACK_JS,
        Output("select-big-data-control", "options"),
        Input("select-big-data-control", "id"),
    )

    @app.callback(Output("big-data-value", "children"), Input("select-big-data-control", "value"))
    def show_value(value):
        return str(value)

    dash_duo.start_server(app)
    selector = dash_duo.wait_for_element("#select-big-data-control", timeout=30)
    selector.click()
    search = dash_duo.wait_for_element("#select-big-data-control input", timeout=30)
    search.send_keys("item-99999")
    dash_duo.wait_for_text_to_equal(".ant-select-item-option-content", "item-99999", timeout=30)
    dash_duo.find_element(".ant-select-item-option-content").click()
    dash_duo.wait_for_text_to_equal("#big-data-value", "99999")
    assert dash_duo.get_logs() == []
