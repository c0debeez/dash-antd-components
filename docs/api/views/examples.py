"""HTTP views for interactive documentation examples."""

from typing import Any

from flask import Response, send_file
from flask.views import MethodView
from flask_smorest import Blueprint

from ..schemas.examples import EventSourcePostSchema
from ..services.examples import create_download_file, event_source_events
from .responses import sse_response

blueprint = Blueprint(
    "documentation-examples",
    __name__,
    url_prefix="/api",
    description="Endpoints used by interactive documentation examples.",
)


@blueprint.route("/button-download")
class ButtonDownload(MethodView):
    """Serve the Button download example."""

    def get(self):
        return send_file(
            create_download_file(),
            mimetype="text/plain",
            as_attachment=True,
            download_name="dash-ant-design-server-example.txt",
        )


@blueprint.route("/event-source-get")
class EventSourceGet(MethodView):
    """Serve the finite GET EventSource stream."""

    def get(self) -> Response:
        return sse_response(event_source_events("GET message"), 0.15)


@blueprint.route("/event-source-post")
class EventSourcePost(MethodView):
    """Serve the finite POST EventSource stream."""

    @blueprint.arguments(EventSourcePostSchema, location="json")
    def post(self, payload: dict[str, Any]) -> Response:
        return sse_response(event_source_events(str(payload["message"])), 0.15)


__all__ = ["blueprint"]
