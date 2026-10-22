"""Icon variant bundles and Dash resource contracts."""

import re
from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).parents[1]
GENERATED = ROOT / "src/components/fragments/icons/generated"


VARIANTS = (("Outlined", "outlined"), ("Filled", "filled"), ("TwoTone", "twotone"))


def test_generated_bundles_cover_each_icon_once():
    icon_modules = ROOT / "node_modules/@ant-design/icons/es/icons"
    for suffix, variant in VARIANTS:
        expected = {path.stem for path in icon_modules.glob(f"*{suffix}.js")}
        generated = GENERATED / f"{suffix}All.ts"
        source = generated.read_text()
        symbols = re.findall(r'^import (\w+) from "@ant-design/icons/es/icons/\w+";', source, re.M)
        assert set(symbols) == expected
        assert len(symbols) == len(expected)
        assert len(re.findall(rf'^    "[a-z0-9-]+-{variant}": \w+,', source, re.M)) == len(expected)

    assert sorted(path.name for path in GENERATED.glob("*.ts")) == sorted(f"{suffix}All.ts" for suffix, _ in VARIANTS)


def test_only_variant_chunks_are_registered():
    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    expected = {f"async-icon-{variant}.js" for _, variant in VARIANTS}
    actual = {path.name for path in (ROOT / "dash_antd_components").glob("async-icon-*.js")}
    assert actual == expected
    assert all(resources[name]["async"] == "lazy" for name in expected)
