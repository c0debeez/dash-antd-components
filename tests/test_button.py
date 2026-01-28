"""
Test cases for Button and Link component navigation functionality.

Tests cover:
- Button rendering with href attribute
- SPA navigation with target="_self"
- External link behavior with target="_blank"
- Different target attributes (_parent, _top)
- Link component navigation
- Various button types and sizes with href
"""

import sys
from pathlib import Path

# Add parent directory to path to import dash_antd_components
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import dash
from dash import Input, Output, dcc, html
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

# =============================================================================
# Test App Fixtures
# =============================================================================

PAGES = {
    "/": {"title": "Home Page", "description": "This is the home page"},
    "/about": {"title": "About Page", "description": "This is the about page"},
    "/contact": {"title": "Contact Page", "description": "This is the contact page"},
    "/profile": {"title": "Profile Page", "description": "This is the profile page"},
}


def create_navigation_app():
    """Create a test app with button navigation functionality."""
    app = dash.Dash(__name__, suppress_callback_exceptions=True)

    app.layout = html.Div(
        [
            dcc.Location(id="url", refresh=False),
            html.Div(id="page-content"),
            html.Div(id="navigation-info"),
        ]
    )

    @app.callback(Output("page-content", "children"), Input("url", "pathname"), prevent_initial_call=False)
    def display_page(pathname):
        """Render page content based on current path."""
        if pathname is None:
            pathname = "/"

        page_info = PAGES.get(pathname, PAGES["/"])

        return html.Div(
            [
                html.H2(page_info["title"], id="page-title"),
                html.P(page_info["description"], id="page-description"),
                html.Span(f"Current path: {pathname}", id="current-path"),
                html.Div(
                    [
                        # target="_self" - SPA routing
                        dac.Button("Home", id="btn-home-self", href="/", target="_self", type="primary"),
                        dac.Button("About", id="btn-about-self", href="/about", target="_self", type="primary"),
                        dac.Button("Contact", id="btn-contact-self", href="/contact", target="_self", type="primary"),
                        dac.Button("Profile", id="btn-profile-self", href="/profile", target="_self", type="primary"),
                        # target="_blank" - new window
                        dac.Button("Home (new)", id="btn-home-blank", href="/", target="_blank", type="default"),
                        dac.Button(
                            "External", id="btn-external", href="https://ant.design/", target="_blank", type="default"
                        ),
                        # target="_parent"
                        dac.Button("Home (parent)", id="btn-home-parent", href="/", target="_parent", type="default"),
                        # target="_top"
                        dac.Button("About (top)", id="btn-about-top", href="/about", target="_top", type="default"),
                        # No target specified - default behavior
                        dac.Button("Home (default)", id="btn-home-default", href="/"),
                        dac.Button("About (default)", id="btn-about-default", href="/about"),
                        # Link components
                        dac.Link("Home Link", id="link-home", href="/", target="_self"),
                        dac.Link("About Link", id="link-about", href="/about", target="_self"),
                        dac.Link("External Link", id="link-external", href="https://ant.design/", target="_blank"),
                    ],
                    id="navigation-buttons",
                ),
            ]
        )

    @app.callback(Output("navigation-info", "children"), Input("url", "pathname"), prevent_initial_call=False)
    def update_navigation_info(pathname):
        """Update navigation info display."""
        if pathname is None:
            raise PreventUpdate
        return html.Div(f"Navigation info: {pathname}", id="nav-info-text")

    return app


# =============================================================================
# End-to-End Tests - Button Rendering
# =============================================================================


def test_bln001_button_with_href_renders(dash_duo):
    """Test that buttons with href attribute render correctly."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    assert dash_duo.find_element("#page-title").text == "Home Page"
    assert dash_duo.find_element("#current-path").text == "Current path: /"

    # Verify navigation buttons are present
    assert dash_duo.find_element("#btn-home-self")
    assert dash_duo.find_element("#btn-about-self")
    assert dash_duo.find_element("#btn-contact-self")
    assert dash_duo.find_element("#btn-profile-self")

    assert dash_duo.get_logs() == [], "browser console should contain no error"


# =============================================================================
# End-to-End Tests - SPA Navigation
# =============================================================================


def test_bln002_button_target_self_spa_navigation(dash_duo):
    """Test that buttons with target='_self' perform SPA navigation."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    # Navigate to About page
    dash_duo.find_element("#btn-about-self").click()
    dash_duo.wait_for_text_to_equal("#page-title", "About Page", timeout=4)
    assert dash_duo.find_element("#current-path").text == "Current path: /about"

    # Navigate to Contact page
    dash_duo.find_element("#btn-contact-self").click()
    dash_duo.wait_for_text_to_equal("#page-title", "Contact Page", timeout=4)
    assert dash_duo.find_element("#current-path").text == "Current path: /contact"

    # Navigate back to Home
    dash_duo.find_element("#btn-home-self").click()
    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln003_button_default_target_spa_navigation(dash_duo):
    """Test buttons without target attribute use default SPA navigation."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    # Click button without target attribute
    dash_duo.find_element("#btn-about-default").click()
    dash_duo.wait_for_text_to_equal("#page-title", "About Page", timeout=4)
    assert dash_duo.find_element("#current-path").text == "Current path: /about"

    # Navigate back
    dash_duo.find_element("#btn-home-default").click()
    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    assert dash_duo.get_logs() == [], "browser console should contain no error"


# =============================================================================
# End-to-End Tests - Target Attributes
# =============================================================================


def test_bln004_button_target_blank_attributes(dash_duo):
    """Test that buttons with target='_blank' have correct attributes."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_element("#btn-home-blank", timeout=4)

    btn_blank = dash_duo.find_element("#btn-home-blank")
    assert btn_blank.get_attribute("target") == "_blank"
    assert btn_blank.get_attribute("href") is not None

    btn_external = dash_duo.find_element("#btn-external")
    assert btn_external.get_attribute("target") == "_blank"
    assert "ant.design" in btn_external.get_attribute("href")

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln005_button_target_parent_attributes(dash_duo):
    """Test that buttons with target='_parent' have correct attributes."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_element("#btn-home-parent", timeout=4)

    btn_parent = dash_duo.find_element("#btn-home-parent")
    assert btn_parent.get_attribute("target") == "_parent"
    assert btn_parent.get_attribute("href") is not None

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln006_button_target_top_attributes(dash_duo):
    """Test that buttons with target='_top' have correct attributes."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_element("#btn-about-top", timeout=4)

    btn_top = dash_duo.find_element("#btn-about-top")
    assert btn_top.get_attribute("target") == "_top"
    assert btn_top.get_attribute("href") is not None

    assert dash_duo.get_logs() == [], "browser console should contain no error"


# =============================================================================
# End-to-End Tests - Link Component
# =============================================================================


def test_bln007_link_component_navigation(dash_duo):
    """Test that Link component navigation works correctly."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    # Navigate using Link
    dash_duo.find_element("#link-about").click()
    dash_duo.wait_for_text_to_equal("#page-title", "About Page", timeout=4)
    assert dash_duo.find_element("#current-path").text == "Current path: /about"

    # Navigate back
    dash_duo.find_element("#link-home").click()
    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln008_link_external_attributes(dash_duo):
    """Test that external Link has correct attributes."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_element("#link-external", timeout=4)

    link_external = dash_duo.find_element("#link-external")
    assert link_external.get_attribute("target") == "_blank"
    assert "ant.design" in link_external.get_attribute("href")

    assert dash_duo.get_logs() == [], "browser console should contain no error"


# =============================================================================
# End-to-End Tests - Navigation Sequences
# =============================================================================


def test_bln009_multiple_navigation_sequence(dash_duo):
    """Test a sequence of multiple navigations."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_text_to_equal("#page-title", "Home Page", timeout=4)

    pages_sequence = [
        ("#btn-about-self", "About Page", "/about"),
        ("#btn-contact-self", "Contact Page", "/contact"),
        ("#btn-profile-self", "Profile Page", "/profile"),
        ("#btn-home-self", "Home Page", "/"),
    ]

    for btn_id, expected_title, expected_path in pages_sequence:
        dash_duo.find_element(btn_id).click()
        dash_duo.wait_for_text_to_equal("#page-title", expected_title, timeout=4)
        assert dash_duo.find_element("#current-path").text == f"Current path: {expected_path}"

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln010_navigation_callback_updates(dash_duo):
    """Test that navigation callbacks update correctly."""
    app = create_navigation_app()
    dash_duo.start_server(app)

    dash_duo.wait_for_element("#nav-info-text", timeout=4)
    assert "Navigation info: /" in dash_duo.find_element("#nav-info-text").text

    dash_duo.find_element("#btn-about-self").click()
    dash_duo.wait_for_text_to_equal("#page-title", "About Page", timeout=4)
    assert "Navigation info: /about" in dash_duo.find_element("#nav-info-text").text

    assert dash_duo.get_logs() == [], "browser console should contain no error"


# =============================================================================
# End-to-End Tests - Button Variants
# =============================================================================


def test_bln011_button_href_without_target(dash_duo):
    """Test button with href but no target attribute."""
    app = dash.Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Test Button", id="test-btn", href="/test-page"),
        ]
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#test-btn", timeout=4)

    btn = dash_duo.find_element("#test-btn")
    assert btn.get_attribute("href") is not None
    target_attr = btn.get_attribute("target")
    assert target_attr is None or target_attr == ""

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln012_button_types_with_href(dash_duo):
    """Test buttons with different types (primary, default, etc.) and href."""
    app = dash.Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Primary", id="btn-primary", href="/test", type="primary"),
            dac.Button("Default", id="btn-default", href="/test", type="default"),
            dac.Button("Dashed", id="btn-dashed", href="/test", type="dashed"),
            dac.Button("Text", id="btn-text", href="/test", type="text"),
            dac.Button("Link", id="btn-link", href="/test", type="link"),
        ]
    )

    dash_duo.start_server(app)

    for btn_id in ["btn-primary", "btn-default", "btn-dashed", "btn-text", "btn-link"]:
        dash_duo.wait_for_element(f"#{btn_id}", timeout=4)
        btn = dash_duo.find_element(f"#{btn_id}")
        assert btn.get_attribute("href") is not None

    assert dash_duo.get_logs() == [], "browser console should contain no error"


def test_bln013_button_sizes_with_href(dash_duo):
    """Test buttons with different sizes and href."""
    app = dash.Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Large", id="btn-large", href="/test", size="large"),
            dac.Button("Middle", id="btn-middle", href="/test", size="middle"),
            dac.Button("Small", id="btn-small", href="/test", size="small"),
        ]
    )

    dash_duo.start_server(app)

    for btn_id in ["btn-large", "btn-middle", "btn-small"]:
        dash_duo.wait_for_element(f"#{btn_id}", timeout=4)
        btn = dash_duo.find_element(f"#{btn_id}")
        assert btn.get_attribute("href") is not None

    assert dash_duo.get_logs() == [], "browser console should contain no error"
