"""Run the Dash Ant Design documentation application."""

from . import create_app
from .core.paths import is_local_component_import

if __name__ == "__main__":
    server = create_app()
    server.extensions["dash"].run(debug=is_local_component_import(), dev_tools_ui=False)
