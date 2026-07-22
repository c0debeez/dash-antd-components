"""Executable examples used by the Markdown documentation."""

from .data_entry.date_picker import DEMOS as DATE_PICKER_DEMOS
from .feedback.actions import DEMOS as FEEDBACK_DEMOS
from .general.button import DEMOS as BUTTON_DEMOS
from .general.float_button import DEMOS as FLOAT_BUTTON_DEMOS
from .general.icon import DEMOS as ICON_DEMOS
from .general.typography import DEMOS as TYPOGRAPHY_DEMOS
from .other.config_provider import DEMOS as CONFIG_PROVIDER_DEMOS

DEMOS = {
    demo.id: demo
    for demo in (
        *BUTTON_DEMOS,
        *FLOAT_BUTTON_DEMOS,
        *ICON_DEMOS,
        *TYPOGRAPHY_DEMOS,
        *DATE_PICKER_DEMOS,
        *FEEDBACK_DEMOS,
        *CONFIG_PROVIDER_DEMOS,
    )
}


def register_callbacks(app):
    """Register callbacks owned by example modules exactly once."""
    from .feedback.actions import register_callbacks as register_feedback
    from .general.button import register_callbacks as register_button
    from .general.float_button import register_callbacks as register_float_button
    from .general.typography import register_callbacks as register_typography
    from .other.config_provider import register_callbacks as register_config_provider

    register_button(app)
    register_float_button(app)
    register_typography(app)
    register_feedback(app)
    register_config_provider(app)


__all__ = ["DEMOS", "register_callbacks"]
