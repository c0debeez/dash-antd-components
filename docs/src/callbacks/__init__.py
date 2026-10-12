"""Central registration for documentation callbacks."""

from __future__ import annotations

from importlib import import_module
from pkgutil import walk_packages
from weakref import WeakSet

from dash import Dash

_REGISTERED_APPS: WeakSet[Dash] = WeakSet()


def callback_modules() -> tuple[str, ...]:
    prefix = f"{__name__}."
    return tuple(
        sorted(
            module.name
            for module in walk_packages(__path__, prefix)  # type: ignore[name-defined]
            if not module.ispkg
        )
    )


def register_callbacks(app: Dash) -> None:
    """Register every callback module exactly once for one Dash app."""
    if app in _REGISTERED_APPS:
        return
    for module_name in callback_modules():
        register = getattr(import_module(module_name), "register_callbacks", None)
        if register is not None:
            start = len(app._callback_list)
            register(app)
            if not module_name.startswith(f"{__name__}.app."):
                # Examples from every page are registered together; omit them from
                # the devtools graph without disabling their callbacks.
                for callback in app._callback_list[start:]:
                    callback["hidden"] = True
    _REGISTERED_APPS.add(app)


__all__ = ["register_callbacks"]
