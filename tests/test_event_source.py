import json
import shutil
import subprocess
from pathlib import Path


def test_event_source_runtime():
    root = Path(__file__).resolve().parents[1]
    node = shutil.which("node")
    assert node is not None
    subprocess.run([node, "--test", "tests/js/event-source.cjs"], cwd=root, check=True)  # noqa: S603


def test_event_source_json_safe_api_and_defaults():
    import dash_antd_components as dac

    root = Path(__file__).resolve().parents[1]
    props = dac.EventSource(
        url="/events",
        autoReconnect=True,
        reconnectMaxDelay=30000,
        retryUnsafeMethods=False,
        messageThrottle=100,
        messageBatchSize=100,
        streamDataEnabled=True,
        streamDataMaxLength=4096,
        maxEventSize=1048576,
        messages=[{"data": "hello", "event": "message", "id": "1", "timestamp": 1, "sequence": 1}],
    ).to_plotly_json()["props"]
    assert json.loads(json.dumps(props)) == props
    metadata = json.loads((root / "dash_antd_components/metadata.json").read_text())
    component = next(value for value in metadata.values() if value["displayName"] == "EventSource")
    for name, default in {
        "immediate": "true",
        "autoReconnect": "false",
        "messageThrottle": "0",
        "maxEventSize": "1048576",
        "streamDataEnabled": "true",
    }.items():
        assert component["props"][name]["defaultValue"]["value"] == default
