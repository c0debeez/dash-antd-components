"""ASGI and local development entry point for the documentation project."""

import uvicorn

if __package__:
    from .src import asgi_app, create_app
else:
    from src import asgi_app, create_app  # pyright: ignore[reportAttributeAccessIssue]

fastapi_app = create_app()
app = asgi_app(fastapi_app)


def main() -> None:
    """Run the documentation ASGI application from the docs directory."""
    fastapi_app.state.dash.enable_dev_tools(debug=True, dev_tools_ui=False)
    uvicorn.run("app:app", host="127.0.0.1", port=8050, reload=True)


if __name__ == "__main__":
    main()
