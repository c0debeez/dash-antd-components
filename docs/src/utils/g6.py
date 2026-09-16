"""Translate G6 demo display data without changing graph identifiers."""

import json
from copy import deepcopy

from ..config import RESOURCES_PATH

LABELS = json.loads((RESOURCES_PATH / "g6" / "labels.json").read_text(encoding="utf-8"))
ENGLISH_LABELS = {value: key for key, value in LABELS.items()}
TEXT_FIELDS = {"label", "labelText", "text", "name", "position", "currency", "variableName", "statusLabel"}


def localize_g6_data(data, locale="zh-cn"):
    chinese = locale.lower().startswith("zh")
    translations = LABELS if chinese else ENGLISH_LABELS

    def translate(value):
        return translations.get(value, value) if isinstance(value, str) else value

    def visit(value):
        if isinstance(value, list):
            return [visit(item) for item in value]
        if not isinstance(value, dict):
            return value
        result = {key: translate(item) if key in TEXT_FIELDS else visit(item) for key, item in value.items()}
        if "nodes" in result:
            for node in result["nodes"]:
                detail = node.setdefault("data", {})
                detail.setdefault("label", translate(node.get("name", node["id"])))
                if "status" in detail:
                    detail["statusLabel"] = translate(detail["status"])
        return result

    return visit(deepcopy(data))
