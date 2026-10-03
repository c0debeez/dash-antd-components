"""Shared behavior for OpenAI-backed SSE endpoints."""

from ...config import Settings

LLM_ERROR_EVENT = "llm-error"


def openai_error_message(error: Exception, settings: Settings) -> str:
    """Return an actionable, credential-safe message for the browser."""
    detail = str(error)
    if isinstance(error, (RuntimeError, ValueError)) and detail.startswith("OPENAI_"):
        return detail
    from openai import APIConnectionError, APIStatusError, APITimeoutError

    if isinstance(error, APITimeoutError):
        return "OpenAI 兼容服务响应超时，请稍后重试。"
    if isinstance(error, APIConnectionError):
        return "无法连接 OpenAI 兼容服务，请检查 OPENAI_BASE_URL、网络和代理配置。"
    if isinstance(error, APIStatusError):
        if error.status_code == 404:
            return (
                f"OpenAI 兼容服务返回 404：服务地址可访问，但未找到 Chat Completions 路由或模型 "
                f"{settings.openai_model!r}。请检查 OPENAI_BASE_URL 和 OPENAI_MODEL。"
            )
        return f"OpenAI 兼容服务请求失败（HTTP {error.status_code}），请检查服务配置后重试。"
    if detail.startswith("OPENAI_"):
        return detail
    return "OpenAI 生成失败，请检查输入和服务配置后重试。"


__all__ = ["LLM_ERROR_EVENT", "openai_error_message"]
