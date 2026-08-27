"""Generate React-style Ant Design icon factories for the Dash Icon component."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ICON_MODULE_DIR = ROOT / "node_modules" / "@ant-design" / "icons" / "es" / "icons"
OUTPUT_PATH = ROOT / "dash_antd_components" / "icons.py"
VARIANTS = {
    "Outlined": "outlined",
    "Filled": "filled",
    "TwoTone": "twotone",
}


def kebab_case(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1-\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1-\2", name).lower()


def icon_specs() -> list[tuple[str, str]]:
    specs: list[tuple[str, str]] = []
    for suffix, variant in VARIANTS.items():
        for path in ICON_MODULE_DIR.glob(f"*{suffix}.js"):
            export_name = path.stem
            icon = f"{kebab_case(export_name.removesuffix(suffix))}-{variant}"
            specs.append((export_name, icon))
    if not specs:
        raise RuntimeError(f"No Ant Design icon modules found in {ICON_MODULE_DIR}")
    return sorted(specs)


def render(specs: list[tuple[str, str]]) -> str:
    exports = ",\n    ".join(repr(export_name) for export_name, _ in specs)
    factories = "\n".join(f"{export_name} = _icon_factory({icon!r}, {export_name!r})" for export_name, icon in specs)
    return f'''"""Generated Ant Design icon factories. Do not edit manually."""

from typing import Any, cast

from .Icon import Icon


def _icon_factory(icon: str, export_name: str) -> type[Icon]:
    def factory(**kwargs: Any) -> Icon:
        kwargs.setdefault("icon", icon)
        return Icon(**kwargs)

    factory.__name__ = export_name
    factory.__qualname__ = export_name
    factory.__doc__ = f"Create the {{export_name}} icon."
    return cast(type[Icon], factory)


{factories}


__all__ = [
    {exports},
]
'''


def main() -> None:
    OUTPUT_PATH.write_text(render(icon_specs()), encoding="utf-8")


if __name__ == "__main__":
    main()
