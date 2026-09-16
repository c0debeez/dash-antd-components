from dash import Dash

from docs.src.callbacks.feedback.spin import register_callbacks
from docs.src.layouts.feedback.spin.layout import dash_state


def test_spin_state_callback_output_is_in_dash_component_tree():
    components = {component.id: component for component in dash_state()._traverse_ids()}
    assert {"spin-state", "spin-state-spinning", "spin-state-percent", "spin-state-output"} <= components.keys()

    app = Dash(__name__)
    register_callbacks(app)
    assert any("spin-state-output.code" in callback["output"] for callback in app._callback_list)
