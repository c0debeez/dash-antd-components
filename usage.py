"""Run the Dash Ant Design documentation application."""

from docs import create_app

app = create_app()


if __name__ == "__main__":
    app.run(debug=True, dev_tools_ui=False)
