"""Update translated Dash trees without replacing unchanged components."""

from __future__ import annotations

import json
from typing import Any

from dash import Patch, no_update
from plotly.utils import PlotlyJSONEncoder


def serialized_tree(value: Any) -> Any:
    return json.loads(json.dumps(value, cls=PlotlyJSONEncoder))


def assign_locale_change(patch: Patch, path: tuple[str | int, ...], value: Any) -> None:
    target = patch
    for segment in path[:-1]:
        target = target[segment]
    target[path[-1]] = value


def visit_locale_changes(patch: Patch, before: Any, after: Any, path: tuple[str | int, ...]) -> bool:
    if before == after:
        return False
    if type(before) is not type(after):
        assign_locale_change(patch, path, after)
        return True
    if isinstance(after, dict) and before.keys() == after.keys():
        changed = False
        for key in after:
            changed = visit_locale_changes(patch, before[key], after[key], (*path, key)) or changed
        return changed
    if isinstance(after, list) and len(before) == len(after):
        changed = False
        for index, item in enumerate(after):
            changed = visit_locale_changes(patch, before[index], item, (*path, index)) or changed
        return changed
    assign_locale_change(patch, path, after)
    return True


def localized_patch(previous: Any, current: Any) -> Any:
    """Patch changed leaves; replace a subtree only when its shape changes."""
    previous = serialized_tree(previous) if previous is not None else None
    current = serialized_tree(current)
    if previous is None or type(previous) is not type(current):
        return current
    if isinstance(current, dict) and previous.keys() != current.keys():
        return current
    if isinstance(current, list) and len(previous) != len(current):
        return current

    patch = Patch()
    return patch if visit_locale_changes(patch, previous, current, ()) else no_update
