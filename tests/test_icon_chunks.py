"""Icon category bundles and Dash resource contracts."""

import gzip
import re
from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).parents[1]
GENERATED = ROOT / "src/components/fragments/icons/generated"


def test_generated_bundles_cover_each_icon_once():
    icon_modules = ROOT / "node_modules/@ant-design/icons/es/icons"
    expected = {p.stem for suffix in ("Outlined", "Filled", "TwoTone") for p in icon_modules.glob(f"*{suffix}.js")}
    registry = (GENERATED / "registry.ts").read_text()
    groups = re.findall(r'register\(\s*"([^"]+)",\s*.*webpackChunkName: "async-icon-(\w+)" \*/ "\./\2"\)\s*\);', registry)
    assert {p.stem for p in GENERATED.glob("*.ts")} == {"registry", *(group for _, group in groups)}
    symbols, names = [], []
    for keys, group in groups:
        source = (GENERATED / f"{group}.ts").read_text()
        imports = re.findall(r'^import (\w+) from "@ant-design/icons/es/icons/\1";', source, re.M)
        entries = re.findall(r'^    "([a-z0-9-]+-(?:outlined|filled|twotone))": (\w+),', source, re.M)
        assert entries == list(zip(keys.split(), imports, strict=True))
        names.extend(keys.split())
        symbols.extend(imports)
        if group == "common":
            assert {"search-outlined", "user-outlined", "menu-fold-outlined"} <= set(keys.split())
    assert len(names) == len(set(names))
    assert sorted(symbols) == sorted(expected)


def test_category_chunks_are_lazy_and_bounded():
    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    expected = {f"async-icon-{p.stem}.js" for p in GENERATED.glob("*.ts") if p.stem != "registry"}
    chunks = list((ROOT / "dash_antd_components").glob("async-icon-*.js"))
    assert {path.name for path in chunks} == expected
    assert all(resources[name]["async"] == "lazy" for name in expected)
    for path in chunks:
        budget = 24 if path.name == "async-icon-common.js" else 64
        assert len(gzip.compress(path.read_bytes())) < budget * 1024, path.name
