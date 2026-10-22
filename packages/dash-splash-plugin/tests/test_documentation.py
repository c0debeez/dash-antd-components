from pathlib import Path
from runpy import run_path

import tomllib

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_pypi_metadata_references_the_project_readme():
    pyproject = tomllib.loads(
        (PROJECT_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )

    assert pyproject["project"]["readme"] == "README.md"
    assert pyproject["project"]["version"] == "0.1.0"
    assert (PROJECT_ROOT / pyproject["project"]["readme"]).is_file()


def test_readmes_document_current_setup_and_installation():
    english = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (PROJECT_ROOT / "README.zh-CN.md").read_text(encoding="utf-8")

    for readme in (english, chinese):
        assert 'pip install "dash-splash-plugin==0.1.0"' in readme
        assert "root_selector" not in readme
        assert "required_selectors" not in readme
        assert "pending_selector" not in readme
        assert "hide_default_loading" not in readme
        assert "minimum_display_ms" not in readme
        assert "overlay_id" not in readme
        assert "spinner_size_px" not in readme
        assert "spinner_stroke_px" not in readme
        assert "size" in readme
        assert "thickness" in readme
        assert "text" in readme
        assert "html.dark" in readme
        assert "theme_store" not in readme
        assert "sync_theme" not in readme
        assert "wait_for" not in readme
        assert "timeout" not in readme
        assert "theme_storage_key" not in readme
        assert "wait_for_initial_callbacks" not in readme
        assert "stabilize_selectors" not in readme
        assert "pip install dash-ant-design" in readme
        assert "usage-header" not in readme
        assert "usage-sidebar-menu" not in readme
        assert "dash-ant-design  # Python 3.10+" not in readme
        assert "index_string" in readme
        assert "prefers-color-scheme" in readme
        assert "dash_theme_component_id" not in readme
        assert 'setup(loader="fade-arc")' in readme
        assert 'setup(loader="antd")' in readme

        assert "automatically uses the `antd`" not in readme
        assert "自动使用\n`antd` loader" not in readme
        assert "LOADING-UI-LICENSE" not in readme
        assert "dash-splash-plugin examples." not in readme
        assert "Installed examples" not in readme
        assert "内置示例" not in readme


def test_readmes_link_to_each_other():
    english = (PROJECT_ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (PROJECT_ROOT / "README.zh-CN.md").read_text(encoding="utf-8")

    chinese_link = "[简体中文](https://github.com/C0deBeez/dash-splash-plugin/blob/master/README.zh-CN.md)"
    english_link = "[English](https://github.com/C0deBeez/dash-splash-plugin/blob/master/README.md)"

    for readme in (english, chinese):
        assert chinese_link in readme
        assert english_link in readme


def test_package_does_not_duplicate_project_readmes():
    package_root = PROJECT_ROOT / "src" / "dash_splash_plugin"

    assert not (package_root / "README.md").exists()
    assert not (package_root / "README.zh-CN.md").exists()


def test_usage_gallery_defaults_to_blue_without_duplicate_blue_option():
    gallery = run_path(str(PROJECT_ROOT / "usage.py"))
    preview_colors = gallery["PREVIEW_COLORS"]
    loader_preview = gallery["loader_preview"]

    assert preview_colors["default"] == ("Default", "#1890ff")
    assert "blue" not in preview_colors
    assert "color: #1890ff" in loader_preview("antd")
    assert "--preview-size:32px" in loader_preview("antd")
    assert 'data-dash-loading-ui="fade-arc"' in loader_preview("fade-arc")
    assert "--preview-size:32px" in loader_preview("ring")
