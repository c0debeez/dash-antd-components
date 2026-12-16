import gzip
import json
from pathlib import Path

from plotly.utils import PlotlyJSONEncoder

import dash_antd_components as dac


def test_composable_editor_roundtrip():
    doc = {"type": "doc", "content": [{"type": "paragraph"}]}
    editor = dac.RichTextEditor(
        [
            dac.RichTextToolbar([dac.RichTextControlsGroup([dac.RichTextControl(action="bold")])]),
            dac.RichTextContent(),
            dac.RichTextBubbleMenu(items=["italic"]),
            dac.RichTextFloatingMenu(items=["table"]),
            dac.RichTextFooter(showCount=True),
        ],
        value=doc,
        format="json",
        toolbar={"sticky": True},
        command={"action": "insertText", "text": "a", "commandId": 1},
        persisted_props=["value"],
    )
    props = json.loads(json.dumps(editor, cls=PlotlyJSONEncoder))["props"]
    assert props["value"] == doc
    assert props["command"]["commandId"] == 1
    assert [c["type"] for c in props["children"]] == [
        "RichTextToolbar", "RichTextContent", "RichTextBubbleMenu", "RichTextFloatingMenu", "RichTextFooter"
    ]


def test_editor_lazy_assets():
    root = Path(dac.__file__).parent
    lazy = {r["relative_package_path"] for r in dac._js_dist if r.get("async") == "lazy"}
    for suffix, budget_kib in [("", 320), ("-markdown", 32), ("-code", 5)]:
        name = f"async-rich-text{suffix}.js"
        assert name in lazy
        assert len(gzip.compress((root / name).read_bytes())) < budget_kib * 1024
