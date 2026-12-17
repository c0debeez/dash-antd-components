import json
from pathlib import Path

import dash_antd_components as dac


def test_generated_persistence_defaults():
    metadata = json.loads(Path(dac.__file__).with_name("metadata.json").read_text())
    defaults = {
        entry["displayName"]: entry["persistedProps"]
        for entry in metadata.values()
        if "persistedProps" in entry
    }
    assert defaults["Input"] == ["value"]
    assert "PasswordInput" not in defaults
    assert not {"persistence", "persisted_props", "persistence_type"}.intersection(dac.PasswordInput()._prop_names)
    for name, fields in defaults.items():
        kwargs = {"data": None} if name in {"JsonTree", "JsonViewer"} else {}
        component = getattr(dac, name)(**kwargs)
        assert fields and set(fields) <= set(component._prop_names), name
