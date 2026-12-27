import socket


def start_react19_app(dash_duo, app):
    # Set the port before Dash starts its thread: its initial readiness check can
    # otherwise hit an unrelated application already running on port 8050.
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.server.port = port
    dash_duo.start_server(app, port=port)
    assert dash_duo.driver.execute_script("return window.React.version") == "19.2.4"
