"""Code examples share the page scrollbar palette in both directions."""

import socket

from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


def test_chart_code_scrollbars_match_page(dash_duo):
    app = create_app({"TESTING": True})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    driver = dash_duo.driver
    driver.get(f"{dash_duo.server_url}/components/chart")
    dash_duo.wait_for_element("#chart-scenario-code.dac-highlight", timeout=45)
    dash_duo.wait_for_element("#document-scrollbar", timeout=15)
    driver.execute_script(r"""
        dash_clientside.set_props('chart-scenario-code', {
            code: Array(80).fill('value = "' + 'long code '.repeat(50) + '"').join('\n'),
            style: {width: 320, maxHeight: 160, overflow: 'auto'}
        });
    """)
    for mode, color in (("light", "rgb(140, 149, 159)"), ("dark", "rgb(72, 79, 88)")):
        driver.execute_script("dash_clientside.set_props('preferences', {data: {theme: arguments[0], locale: 'zh-cn'}});", mode)
        WebDriverWait(driver, 15).until(
            lambda browser, mode=mode: browser.execute_script(
                "return document.documentElement.classList.contains(arguments[0])", mode
            )
        )
        styles = driver.execute_script("""
            return ['#chart-scenario-code', '#document-scrollbar'].map(selector => {
                const style = getComputedStyle(document.querySelector(selector));
                return [style.scrollbarColor, style.scrollbarWidth];
            });
        """)
        assert styles == [[f"{color} rgba(0, 0, 0, 0)", "thin"]] * 2
        assert driver.execute_script("""
            const code = document.getElementById('chart-scenario-code');
            code.scrollLeft = 60;
            code.scrollTop = 60;
            return code.scrollWidth > code.clientWidth && code.scrollHeight > code.clientHeight
                && code.scrollLeft > 0 && code.scrollTop > 0;
        """)
    assert dash_duo.get_logs() == []
