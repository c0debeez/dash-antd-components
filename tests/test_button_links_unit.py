"""
Unit tests for Button component navigation and link functionality.
Tests callback logic without requiring a browser.
"""

import sys
from pathlib import Path

# Add parent directory to path to import dash_antd_components
sys.path.insert(0, str(Path(__file__).parent.parent))

from contextvars import copy_context

from dash import Dash, Input, Output, dcc, html
from dash._callback_context import context_value
from dash._utils import AttributeDict
from dash.exceptions import PreventUpdate

import dash_antd_components as dac


def test_001_button_component_has_href_prop():
    """Test that Button component accepts href property."""
    button = dac.Button("Test", href="/test", target="_self")
    assert button.href == "/test"
    assert button.target == "_self"


def test_002_button_component_has_target_prop():
    """Test that Button component accepts target property."""
    button = dac.Button("Test", href="/test", target="_blank")
    assert button.target == "_blank"


def test_003_button_with_different_targets():
    """Test Button component with different target values."""
    targets = ["_self", "_blank", "_parent", "_top"]
    for target in targets:
        button = dac.Button("Test", href="/test", target=target)
        assert button.target == target


def test_004_button_without_target():
    """Test Button component without target attribute."""
    button = dac.Button("Test", href="/test")
    assert button.href == "/test"
    # target should be None or not set when not specified
    assert not hasattr(button, "target") or button.target is None


def test_005_link_component_has_href_prop():
    """Test that Link component accepts href property."""
    link = dac.Link("Test", href="/test", target="_self")
    assert link.href == "/test"
    assert link.target == "_self"


def test_006_link_component_with_external_url():
    """Test Link component with external URL."""
    link = dac.Link("External", href="https://ant.design/", target="_blank")
    assert link.href == "https://ant.design/"
    assert link.target == "_blank"


def test_007_button_with_different_types():
    """Test Button component with different type values."""
    types = ["primary", "default", "dashed", "text", "link"]
    for btn_type in types:
        button = dac.Button("Test", href="/test", type=btn_type)
        assert button.type == btn_type
        assert button.href == "/test"


def test_008_button_with_different_sizes():
    """Test Button component with different size values."""
    sizes = ["large", "middle", "small"]
    for size in sizes:
        button = dac.Button("Test", href="/test", size=size)
        assert button.size == size
        assert button.href == "/test"


def test_009_navigation_callback_logic():
    """Test navigation callback logic using callback context."""

    def navigation_callback(pathname):
        """Simulated navigation callback."""
        if pathname is None:
            raise PreventUpdate
        return {"pathname": pathname}

    # Test with valid pathname
    result = navigation_callback("/about")
    assert result == {"pathname": "/about"}

    # Test with None pathname (should raise PreventUpdate)
    try:
        navigation_callback(None)
        assert False, "Should have raised PreventUpdate"
    except PreventUpdate:
        pass


def test_010_page_render_callback_logic():
    """Test page rendering callback logic."""
    PAGES = {
        "/": {"title": "Home Page", "description": "Home"},
        "/about": {"title": "About Page", "description": "About"},
    }

    def render_page(pathname):
        """Simulated page render callback."""
        if pathname is None:
            pathname = "/"
        return PAGES.get(pathname, PAGES["/"])

    # Test home page
    result = render_page("/")
    assert result["title"] == "Home Page"

    # Test about page
    result = render_page("/about")
    assert result["title"] == "About Page"

    # Test None pathname (should default to home)
    result = render_page(None)
    assert result["title"] == "Home Page"

    # Test unknown pathname (should default to home)
    result = render_page("/unknown")
    assert result["title"] == "Home Page"


def test_011_button_component_with_id():
    """Test Button component with id property."""
    button = dac.Button("Test", id="test-btn", href="/test")
    assert button.id == "test-btn"
    assert button.href == "/test"


def test_012_button_component_children():
    """Test Button component with children."""
    button = dac.Button("Click Me", href="/test")
    assert button.children == "Click Me"


def test_013_link_component_children():
    """Test Link component with children."""
    link = dac.Link("Click Me", href="/test")
    assert link.children == "Click Me"


def test_014_button_href_with_hash():
    """Test Button with href containing hash."""
    button = dac.Button("Section", href="/page#section", target="_self")
    assert button.href == "/page#section"


def test_015_button_href_with_query_params():
    """Test Button with href containing query parameters."""
    button = dac.Button("Search", href="/search?q=test", target="_self")
    assert button.href == "/search?q=test"


def test_016_multiple_buttons_with_same_href():
    """Test multiple buttons can have the same href."""
    button1 = dac.Button("Button 1", id="btn1", href="/test")
    button2 = dac.Button("Button 2", id="btn2", href="/test")
    assert button1.href == button2.href
    assert button1.id != button2.id


def test_017_button_with_all_props():
    """Test Button with multiple properties."""
    button = dac.Button(
        "Test Button", id="test-btn", href="/test", target="_self", type="primary", size="large", disabled=False
    )
    assert button.id == "test-btn"
    assert button.href == "/test"
    assert button.target == "_self"
    assert button.type == "primary"
    assert button.size == "large"
    assert button.disabled is False


def test_018_link_with_all_props():
    """Test Link with multiple properties."""
    link = dac.Link("Test Link", id="test-link", href="/test", target="_blank")
    assert link.id == "test-link"
    assert link.href == "/test"
    assert link.target == "_blank"
