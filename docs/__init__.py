"""Documentation application for dash-ant-design."""


def create_app(*args, **kwargs):
    """Create the documentation app without importing it during doc generation."""
    from .app import create_app as factory

    return factory(*args, **kwargs)


__all__ = ["create_app"]
