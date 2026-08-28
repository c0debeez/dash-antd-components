"""HTTP views for streaming Markdown examples."""

from flask import Response, request
from flask.views import MethodView
from flask_smorest import Blueprint

from ..services.markdown import markdown_events, markdown_syntax_events
from .responses import sse_response

blueprint = Blueprint(
    "documentation-markdown",
    __name__,
    description="Streaming endpoints used by Markdown documentation examples.",
)


@blueprint.route("/markdown-sse")
class MarkdownStream(MethodView):
    """Stream the localized Markdown example."""

    def get(self) -> Response:
        return sse_response(markdown_events(request.args.get("locale", "zh-cn")), 0.12)


@blueprint.route("/markdown-syntax-sse")
class MarkdownSyntaxStream(MethodView):
    """Stream the selected incomplete-Markdown syntax example."""

    def get(self) -> Response:
        return sse_response(
            markdown_syntax_events(
                request.args.get("demo", "mixed"),
                request.args.get("locale", "zh-cn"),
            ),
            0.06,
        )


__all__ = ["blueprint"]
