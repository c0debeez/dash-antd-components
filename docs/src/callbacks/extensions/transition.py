from ...layouts.extensions.transition.layout import (
    register_collapse,
    register_configuration,
    register_content,
    register_presence,
    register_retention,
    register_theme,
)


def register_callbacks(app):
    register_presence(app)
    register_collapse(app)
    register_retention(app)
    register_content(app)
    register_theme(app)
    register_configuration(app)
