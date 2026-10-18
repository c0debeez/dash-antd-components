import json
import re

import pytest
from src.config import API_PATH
from src.utils.i18n import catalog_messages, component_api_description

DND_COMPONENTS = ("DragDropProvider", "Draggable", "Droppable", "Sortable", "DragOverlay")
NEW_PROPERTIES = (
    ("DragDropProvider", "axis"),
    ("DragDropProvider", "publishState"),
    ("Draggable", "publishState"),
    ("Droppable", "publishState"),
    ("Sortable", "elementSelector"),
    ("Sortable", "feedback"),
    ("Sortable", "dropAnimation"),
    ("Sortable", "publishState"),
)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_all_dnd_api_properties_have_catalog_entries(locale):
    api = json.loads(API_PATH.read_text(encoding="utf-8"))["components"]
    messages = catalog_messages(locale)
    expected = {f"api.{component}.{row['property']}" for component in DND_COMPONENTS for row in api[component]["props"]}
    assert not expected - messages.keys()
    assert all(messages[key] for key in expected)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("component,prop", NEW_PROPERTIES)
def test_new_dnd_api_descriptions_are_localized(component, prop, locale):
    description = component_api_description(component, prop, "untranslated", locale)
    assert description != "untranslated"
    contains_chinese = bool(re.search(r"[\u3400-\u9fff]", description))
    assert contains_chinese == (locale == "zh-cn")
