"""Pydantic models for interactive example endpoints."""

from pydantic import BaseModel, ConfigDict, Field


class EventSourcePost(BaseModel):
    """Payload accepted by the POST EventSource example."""

    message: str = "请总结这段内容"


class UploadedFile(BaseModel):
    """Metadata returned for an accepted in-memory upload."""

    model_config = ConfigDict(populate_by_name=True)

    name: str
    size: int
    content_type: str | None = Field(default=None, serialization_alias="contentType")


class UploadResponse(BaseModel):
    """Response returned by the documentation upload endpoint."""

    success: bool
    files: list[UploadedFile]


__all__ = ["EventSourcePost", "UploadedFile", "UploadResponse"]
