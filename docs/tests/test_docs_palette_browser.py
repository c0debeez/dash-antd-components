"""Light documentation surfaces remain distinct and stable across hydration."""

import socket

from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


def test_light_canvas_separates_white_surfaces(dash_duo, tmp_path):
    app = create_app({"TESTING": True})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    driver = dash_duo.driver
    driver.execute_script("localStorage.setItem('preferences', JSON.stringify({theme: 'light', locale: 'zh-cn'}));")
    driver.refresh()
    dash_duo.wait_for_element("#content h1", timeout=30)
    dash_duo.wait_for_element(".overview-source", timeout=30)
    WebDriverWait(driver, 15).until(
        lambda browser: browser.execute_script(
            "return document.documentElement.classList.contains('light') && !!window.__docsThemeInitialized"
        )
    )

    def surfaces():
        return driver.execute_script("""
            return ['html', 'body', '#content-scroll', '.usage-workspace', '#sider', '.overview-source']
                .map(selector => getComputedStyle(document.querySelector(selector)).backgroundColor);
        """)

    expected = ["rgb(247, 248, 250)"] * 4 + ["rgb(255, 255, 255)"] * 2
    assert surfaces() == expected
    driver.set_window_size(1440, 1000)
    dash_duo.wait_for_element("#search-beam > .ant-border-beam", timeout=15)
    assert driver.execute_script("""
        const beams = document.querySelectorAll('#search-beam > .ant-border-beam');
        const style = getComputedStyle(beams[0], '::before');
        return [beams.length, style.width, style.height];
    """) == [1, "120px", "24px"]
    driver.save_screenshot(str(tmp_path / "light-desktop.png"))
    driver.set_window_size(390, 844)
    assert surfaces() == expected
    assert driver.execute_script("return document.documentElement.scrollWidth <= innerWidth")
    driver.save_screenshot(str(tmp_path / "light-mobile.png"))
    assert dash_duo.get_logs() == []
