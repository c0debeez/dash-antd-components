from flask import Flask
from flask_babel import get_locale

from docs import create_app
from docs.extensions.init_dash import dash_app
from docs.i18n import document_text
from docs.paths import MARKDOWN_PATH, is_local_component_import


def test_create_app_configures_flask_babel():
    app = create_app({"TESTING": True})

    assert isinstance(app, Flask)
    assert app.config["TESTING"] is True
    assert "babel" in app.extensions
    assert "dash" in app.extensions

    with app.test_request_context("/", headers={"Accept-Language": "en-US,en;q=0.9"}):
        assert str(get_locale()) == "en_US"
        assert document_text("ui.overview", "zh-cn") == "概览"
        assert document_text("ui.overview", "en-us") == "Overview"


def test_docs_use_dedicated_markdown_root_and_local_component_resources():
    assert (MARKDOWN_PATH / "general" / "button.md").is_file()
    assert dash_app.config.serve_locally is is_local_component_import()


def test_sse_routes_are_registered_on_the_final_flask_app():
    app = create_app({"TESTING": True})
    client = app.test_client()
    cases = (
        ("GET", "/api/examples/event-source-get", None, b"data: GET message 1"),
        ("POST", "/api/examples/event-source-post", {"message": "test"}, b"data: test 1"),
        ("GET", "/markdown-sse?locale=en-us", None, b"data: # SSE streaming Markdown"),
        ("GET", "/markdown-syntax-sse?demo=link&locale=en-us", None, b"data: Learn more"),
    )

    for method, path, payload, expected in cases:
        response = client.open(path, method=method, json=payload, buffered=False)
        assert response.status_code == 200
        assert response.headers["Content-Type"] == "text/event-stream; charset=utf-8"
        assert response.headers["Cache-Control"] == "no-cache, no-transform"
        assert response.headers["X-Accel-Buffering"] == "no"
        assert expected in next(response.response)
        response.close()


def test_translate_cli_exposes_maintenance_commands():
    app = create_app({"TESTING": True})
    runner = app.test_cli_runner()

    help_result = runner.invoke(args=["translate", "--help"])
    assert help_result.exit_code == 0
    assert all(command in help_result.output for command in ("update", "compile", "check"))

    check_result = runner.invoke(args=["translate", "check"])
    assert check_result.exit_code == 0, check_result.output
    assert "Validated" in check_result.output
