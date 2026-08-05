"""Run the Dash Ant Design documentation application."""

from .app import create_app

if __name__ == "__main__":
    create_app().run(debug=True, dev_tools_ui=False, port=5000)
