"""ASGI entry point shared by FastAPI CLI and Vercel."""

from src import asgi_app, create_app

server = create_app()
app = asgi_app(server)
