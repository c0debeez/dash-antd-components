"""FastAPI routes for interactive documentation examples."""

import asyncio

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response, StreamingResponse
from starlette.datastructures import UploadFile

from ..schemas.examples import EventSourcePost, UploadResponse
from ..services.examples import create_download_file, simulated_llm_events, uploaded_file_metadata
from .responses import sse_response

router = APIRouter(prefix="/api", tags=["documentation examples"])


@router.get("/button-download", response_class=Response)
async def button_download() -> Response:
    """Serve the Button download example."""
    return Response(
        create_download_file(),
        media_type="text/plain",
        headers={"Content-Disposition": 'attachment; filename="dash-ant-design-server-example.txt"'},
    )


@router.post("/upload", response_model=UploadResponse, response_model_by_alias=True)
async def upload(request: Request) -> UploadResponse:
    """Accept upload examples and return metadata without persisting files."""
    form = await request.form()
    files = [value for _, value in form.multi_items() if isinstance(value, UploadFile)]
    if not files or not any(file.filename for file in files):
        raise HTTPException(status_code=400, detail="No upload file was provided.")
    await asyncio.sleep(0.6)
    metadata = [uploaded_file_metadata(file.filename, file.content_type, await file.read()) for file in files]
    return UploadResponse(success=True, files=metadata)


@router.get("/event-source-get")
async def event_source_get() -> StreamingResponse:
    """Serve a simulated LLM response over a GET EventSource stream."""
    return sse_response(simulated_llm_events("请简要介绍 Server-Sent Events 的用途"), 0.08)


@router.post("/event-source-post")
async def event_source_post(payload: EventSourcePost) -> StreamingResponse:
    """Serve a prompt-aware simulated LLM response over a POST stream."""
    return sse_response(simulated_llm_events(payload.message), 0.08)


__all__ = ["router"]
