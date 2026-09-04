"""FastAPI router registration."""

from fastapi import FastAPI


def register_api(app: FastAPI) -> None:
    """Register all documentation API modules."""
    from .views.examples import router as examples_router
    from .views.g2 import router as g2_router
    from .views.infographic import router as infographic_router
    from .views.markdown import router as markdown_router

    for router in (examples_router, g2_router, infographic_router, markdown_router):
        app.include_router(router)


__all__ = ["register_api"]
