"""FastAPI router registration."""

from fastapi import FastAPI
from fastapi.routing import APIRoute


def register_api(app: FastAPI) -> None:
    """Register all documentation API modules."""
    from .views.chart import router as chart_router
    from .views.examples import router as examples_router
    from .views.infographic import router as infographic_router
    from .views.markdown import router as markdown_router
    from .views.responses import SSE_RESPONSE_HEADERS, EventStreamResponse
    from .views.socketio import router as socketio_router

    for router in (examples_router, chart_router, infographic_router, markdown_router, socketio_router):
        for route in router.routes:
            if isinstance(route, APIRoute) and route.response_class is EventStreamResponse:
                route.responses[200] = {**route.responses.get(200, {}), "headers": SSE_RESPONSE_HEADERS}
        app.include_router(router)


__all__ = ["register_api"]
