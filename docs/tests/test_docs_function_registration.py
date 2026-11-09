from fastapi.testclient import TestClient

from src import create_app


def test_demo_functions_remain_a_separate_dash_asset():
    app = create_app({"TESTING": True})
    dash_app = app.state.dash
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
    scripts = dash_app._generate_scripts_html()

    assert dash_app._got_first_request["setup_server"]
    assert "/assets/js/bundle.js" not in dash_app.index_string
    assert scripts.count('src="/assets/js/bundle.js?m=') == 1
    assert scripts.index('src="/assets/js/bundle.js?m=') < scripts.index("dash_renderer.v")
    assert dash_app.index_string.index("{%scripts%}") < dash_app.index_string.index("{%renderer%}")
