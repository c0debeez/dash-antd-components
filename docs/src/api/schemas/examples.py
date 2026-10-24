"""Pydantic models for interactive example endpoints."""

from fastapi import UploadFile
from pydantic import BaseModel, ConfigDict, Field


class UploadRequest(BaseModel):
    """Multipart upload accepted by the documentation example."""

    file: list[UploadFile] = Field(description="Files to inspect without persisting them.")


class EventSourcePost(BaseModel):
    """Payload accepted by the POST EventSource example."""

    message: str = Field(default="请总结这段内容", description="Prompt used to generate the simulated event stream.")


class UploadedFile(BaseModel):
    """Metadata returned for an accepted in-memory upload."""

    model_config = ConfigDict(populate_by_name=True)

    name: str = Field(description="Original filename.")
    size: int = Field(description="File size in bytes.")
    content_type: str | None = Field(default=None, serialization_alias="contentType", description="Reported MIME type.")


class UploadResponse(BaseModel):
    """Response returned by the documentation upload endpoint."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"success": True, "files": [{"name": "example.txt", "size": 5, "contentType": "text/plain"}]}]
        }
    )

    success: bool = Field(description="Whether the upload succeeded.")
    files: list[UploadedFile] = Field(description="Metadata for the accepted files.")


class UploadError(BaseModel):
    """Error returned when no upload file is provided."""

    detail: str = Field(description="Reason the upload was rejected.")


__all__ = ["EventSourcePost", "UploadRequest", "UploadError", "UploadedFile", "UploadResponse"]
