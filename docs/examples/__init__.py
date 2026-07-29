"""Executable examples used by the Markdown documentation."""

from .data_entry.date_picker import DEMOS as DATE_PICKER_DEMOS
from .extensions.dnd_kit import DEMOS as DND_KIT_DEMOS
from .extensions.markdown import DEMOS as MARKDOWN_DEMOS
from .feedback.actions import DEMOS as FEEDBACK_DEMOS
from .feedback.skeleton import DEMOS as SKELETON_DEMOS
from .feedback.skeleton import register_callbacks as register_skeleton
from .general.button import DEMOS as BUTTON_DEMOS
from .general.float_button import DEMOS as FLOAT_BUTTON_DEMOS
from .general.icon import DEMOS as ICON_DEMOS
from .general.typography import DEMOS as TYPOGRAPHY_DEMOS
from .layout.divider import DEMOS as DIVIDER_DEMOS
from .layout.flex import DEMOS as FLEX_DEMOS
from .layout.grid import DEMOS as GRID_DEMOS
from .layout.layout import DEMOS as LAYOUT_DEMOS
from .layout.masonry import DEMOS as MASONRY_DEMOS
from .layout.space import DEMOS as SPACE_DEMOS
from .layout.splitter import DEMOS as SPLITTER_DEMOS
from .navigation.anchor import DEMOS as ANCHOR_DEMOS
from .navigation.breadcrumb import DEMOS as BREADCRUMB_DEMOS
from .navigation.dropdown import DEMOS as DROPDOWN_DEMOS
from .navigation.menu import DEMOS as MENU_DEMOS
from .navigation.pagination import DEMOS as PAGINATION_DEMOS
from .navigation.steps import DEMOS as STEPS_DEMOS
from .navigation.tabs import DEMOS as TABS_DEMOS
from .other.config_provider import DEMOS as CONFIG_PROVIDER_DEMOS

DEMOS = {
    demo.id: demo
    for demo in (
        *BUTTON_DEMOS,
        *FLOAT_BUTTON_DEMOS,
        *ICON_DEMOS,
        *TYPOGRAPHY_DEMOS,
        *DIVIDER_DEMOS,
        *FLEX_DEMOS,
        *GRID_DEMOS,
        *LAYOUT_DEMOS,
        *MASONRY_DEMOS,
        *SPACE_DEMOS,
        *SPLITTER_DEMOS,
        *ANCHOR_DEMOS,
        *BREADCRUMB_DEMOS,
        *DROPDOWN_DEMOS,
        *MENU_DEMOS,
        *PAGINATION_DEMOS,
        *STEPS_DEMOS,
        *TABS_DEMOS,
        *DATE_PICKER_DEMOS,
        *DND_KIT_DEMOS,
        *MARKDOWN_DEMOS,
        *FEEDBACK_DEMOS,
        *SKELETON_DEMOS,
        *CONFIG_PROVIDER_DEMOS,
    )
}


def register_callbacks(app):
    """Register callbacks owned by example modules exactly once."""
    from .extensions.dnd_kit import register_callbacks as register_dnd_kit
    from .extensions.markdown import register_callbacks as register_markdown
    from .feedback.actions import register_callbacks as register_feedback
    from .general.button import register_callbacks as register_button
    from .general.float_button import register_callbacks as register_float_button
    from .general.typography import register_callbacks as register_typography
    from .layout.flex import register_callbacks as register_flex
    from .layout.grid import register_callbacks as register_grid
    from .layout.layout import register_callbacks as register_layout
    from .layout.masonry import register_callbacks as register_masonry
    from .layout.space import register_callbacks as register_space
    from .layout.splitter import register_callbacks as register_splitter
    from .navigation.anchor import register_callbacks as register_anchor
    from .navigation.breadcrumb import register_callbacks as register_breadcrumb
    from .navigation.dropdown import register_callbacks as register_dropdown
    from .navigation.menu import register_callbacks as register_menu
    from .navigation.pagination import register_callbacks as register_pagination
    from .navigation.steps import register_callbacks as register_steps
    from .navigation.tabs import register_callbacks as register_tabs
    from .other.config_provider import register_callbacks as register_config_provider

    register_button(app)
    register_float_button(app)
    register_typography(app)
    register_flex(app)
    register_grid(app)
    register_layout(app)
    register_masonry(app)
    register_space(app)
    register_splitter(app)
    register_anchor(app)
    register_breadcrumb(app)
    register_dropdown(app)
    register_menu(app)
    register_pagination(app)
    register_steps(app)
    register_tabs(app)
    register_dnd_kit(app)
    register_markdown(app)
    register_feedback(app)
    register_skeleton(app)
    register_config_provider(app)


__all__ = ["DEMOS", "register_callbacks"]
