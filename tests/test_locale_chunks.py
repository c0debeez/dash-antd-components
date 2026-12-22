"""Ant Design locale chunk registration and measurement contracts."""

import json
import re
import subprocess
from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).parents[1]


def test_antd_locale_chunks_registered_for_dash():
    antd_loader = (ROOT / "src/utils/localeLoaders.ts").read_text(encoding="utf-8")
    antd_chunks = re.findall(r'webpackChunkName: "([^"]+)"', antd_loader)
    antd_names = set(antd_chunks)
    antd_imports = re.findall(
        r'^\s*([a-z]+_[A-Z]+): \(\) =>\s*loadLocale\(\s*import\(/\* webpackChunkName: "([^"]+)" \*/',
        antd_loader,
        flags=re.MULTILINE,
    )
    assert len(antd_imports) == 71
    expected_chunks = {f"async-locale-{locale.split('_')[0]}" for locale, _ in antd_imports}
    assert all(chunk == f"async-locale-{language}" for locale, chunk in antd_imports for language in [locale.split("_")[0]])
    assert antd_names == expected_chunks
    assert "async-locale-other" not in antd_names
    assert all(first == second for first, second in zip(antd_chunks[::2], antd_chunks[1::2], strict=True))

    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    locale_chunks = list((ROOT / "dash_antd_components").glob("async-locale-*.js"))
    assert {chunk.name for chunk in locale_chunks} == {f"{name}.js" for name in antd_names}
    assert not list((ROOT / "dash_antd_components").glob("async-media-locale-*.js"))
    assert all(resources[chunk.name]["async"] == "lazy" for chunk in locale_chunks)
    assert not any(
        re.fullmatch(r"async-[0-9a-f]{12}\.js", chunk.name) for chunk in (ROOT / "dash_antd_components").glob("async-*.js")
    )


def test_locale_chunk_measurement_reports_merged_lazy_assets():
    result = subprocess.run(
        ["node", str(ROOT / "scripts/measure-locale-chunks.mjs"), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    current = json.loads(result.stdout)["current"]
    antd_loader = (ROOT / "src/utils/localeLoaders.ts").read_text(encoding="utf-8")
    expected_chunks = set(re.findall(r'webpackChunkName: "(async-locale-[^"]+)"', antd_loader))
    assert current["antDesign"]["count"] == len(expected_chunks)
    assert current["media"]["count"] == 0
    assert current["total"]["count"] == current["antDesign"]["count"] + current["media"]["count"]
