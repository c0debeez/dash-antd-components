"""Flask-Smorest blueprint registration."""

from flask import Flask


def register_api(app: Flask) -> None:
    """Register all documentation API modules."""
    from ..extensions import api
    from .views.examples import blueprint as examples_blueprint
    from .views.markdown import blueprint as markdown_blueprint

    for blueprint in (examples_blueprint, markdown_blueprint):
        api.register_blueprint(blueprint)


__all__ = ["register_api"]
