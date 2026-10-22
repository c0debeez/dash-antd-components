"""Apply official descriptions to generic Ant Design prop comments and catalogs."""

from __future__ import annotations

import argparse
import io
import json
import re
from pathlib import Path

from babel.messages.pofile import read_po, write_po
from src.config import GENERATED_PATH, LOCALE_PATH
from src.utils.docgen import build_api_index

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = GENERATED_PATH / "antd-api-descriptions.json"
GENERIC = re.compile(r"^Ant Design .+ configuration\.$")

# Props omitted from Ant Design's top-level API tables (slick options, inherited
# popup options, and Dash-facing state) still need useful bilingual descriptions.
CURATED = {
    "Badge": {
        "scrollNumberPrefixCls": ("CSS class prefix for the count display", "数字角标的 CSS 类名前缀"),
    },
    "Carousel": {
        "accessibility": ("Enable keyboard navigation between slides", "是否允许使用键盘切换幻灯片"),
        "centerMode": (
            "Center the active slide and show parts of adjacent slides",
            "是否将当前幻灯片居中并显示相邻幻灯片的一部分",
        ),
        "centerPadding": ("Padding around the centered slide", "居中模式下当前幻灯片两侧的留白"),
        "cssEase": ("CSS timing function for slide transitions", "幻灯片切换动画的 CSS 缓动函数"),
        "edgeFriction": ("Resistance when swiping beyond the first or last slide", "滑动超出首张或末张幻灯片时的阻力系数"),
        "focusOnSelect": ("Select a slide when it is clicked", "点击幻灯片时是否将其设为当前项"),
        "initialSlide": ("Zero-based index of the initially displayed slide", "初始显示的幻灯片索引，从 0 开始"),
        "lazyLoad": (
            "Slide loading strategy: ondemand, progressive or anticipated",
            "幻灯片懒加载策略：ondemand、progressive 或 anticipated",
        ),
        "pauseOnDotsHover": ("Pause autoplay while hovering over the navigation dots", "鼠标悬停在导航点上时是否暂停自动播放"),
        "pauseOnFocus": ("Pause autoplay when a slide receives focus", "幻灯片获得焦点时是否暂停自动播放"),
        "pauseOnHover": ("Pause autoplay while hovering over the carousel", "鼠标悬停在轮播区域时是否暂停自动播放"),
        "slidesToScroll": ("Number of slides advanced per navigation action", "每次切换前进的幻灯片数量"),
        "slidesToShow": ("Number of slides visible at once", "同时显示的幻灯片数量"),
        "swipe": ("Allow swiping between slides", "是否允许滑动切换幻灯片"),
        "swipeToSlide": ("Allow a swipe to advance directly to the nearest slide", "是否允许一次滑动直接切换到最近的幻灯片"),
        "touchMove": ("Allow touch gestures to move slides", "是否允许通过触摸手势移动幻灯片"),
        "useCSS": ("Use CSS transitions for slide animation", "是否使用 CSS transition 实现切换动画"),
        "vertical": ("Arrange slides vertically", "是否纵向排列幻灯片"),
        "previous": ("Previous slide index reported after a change", "切换后回传的上一张幻灯片索引"),
    },
    "Image": {
        "previewCurrent": ("Current preview index reported to Dash", "回传给 Dash 的当前预览图片索引"),
    },
    "ImagePreviewGroup": {
        "fallback": ("Fallback image URL when an item fails to load", "图片加载失败时显示的备用图片地址"),
        "preview": ("Enable preview or configure the preview dialog", "是否启用预览及预览弹窗配置"),
    },
    "Popover": {
        "content": ("Content displayed in the popover", "气泡卡片中显示的内容"),
    },
    "QRCode": {
        "imageSettings": ("Settings for the image placed in the QR code center", "二维码中心图片的配置"),
    },
    "SheetSwitcher": {
        "popover": ("Popover settings for the sheet switcher", "工作表切换器的弹出层配置"),
    },
    "Statistic": {
        "valueRender": ("Named function for rendering the statistic value", "用于渲染统计数值的命名函数"),
    },
    "StatisticTimer": {
        "valueRender": ("Named function for rendering the timer value", "用于渲染计时数值的命名函数"),
    },
    "Table": {
        "paginationInfo": ("Current pagination state reported to Dash", "回传给 Dash 的当前分页状态"),
        "filters": ("Current column filters reported to Dash", "回传给 Dash 的当前列筛选条件"),
        "currentDataSource": ("Records in the current filtered and sorted table view", "当前筛选和排序后的表格数据"),
        "selectedRowKeys": ("Keys of the selected rows", "已选中行的键列表"),
        "selectedRows": ("Records of the selected rows", "已选中行的数据记录"),
        "expandedRowKeys": ("Keys of the expanded rows", "已展开行的键列表"),
    },
    "Tag": {
        "closable": ("Whether the tag shows a close button", "是否显示标签的关闭按钮"),
    },
    "Tooltip": {
        "align": ("Popup alignment options", "弹出层的对齐配置"),
        "arrow": ("Whether to show an arrow, or point it at the target center", "是否显示箭头，或将箭头指向目标中心"),
        "autoAdjustOverflow": ("Automatically adjust placement when the popup overflows", "弹出层超出可视区域时是否自动调整位置"),
        "defaultOpen": ("Whether the popup is open initially", "弹出层初始是否打开"),
        "destroyOnHidden": ("Unmount popup content when hidden", "隐藏弹出层时是否卸载其内容"),
        "fresh": ("Keep popup content updated while hidden", "弹出层隐藏时是否继续更新内容"),
        "getPopupContainer": ("Named function returning the popup container", "返回弹出层挂载容器的命名函数"),
        "mouseEnterDelay": ("Delay in seconds before opening on mouse enter", "鼠标移入后打开弹出层的延迟，单位为秒"),
        "mouseLeaveDelay": ("Delay in seconds before closing on mouse leave", "鼠标移出后关闭弹出层的延迟，单位为秒"),
        "trigger": (
            "Actions that open the popup: hover, focus, click or contextMenu",
            "触发弹出层的方式：hover、focus、click 或 contextMenu",
        ),
        "zIndex": ("Popup stacking order", "弹出层的堆叠层级"),
    },
    "Tour": {
        "steps": ("Tour step definitions", "漫游引导的步骤配置"),
    },
}

CURATED["Popover"].update(CURATED["Tooltip"])

INHERITED = {"DirectoryTree": "Tree", "Popover": "Tooltip", "StatisticTimer": "Statistic"}
CUSTOM_ZH = {
    ("Avatar", "draggable"): "头像图片是否允许拖拽",
    ("DirectoryTree", "loadData"): "异步加载子节点的命名函数",
    ("Image", "placeholder"): "图片加载期间显示的占位内容",
    ("Table", "sorter"): "当前排序结果；多列排序时为结果数组",
}


def replace_comment(source: str, prop: str, old: str, new: str) -> str:
    pattern = re.compile(rf"(?m)^([ \t]*)/\*\* {re.escape(old)} \*/(?=\n\1{re.escape(prop)}\??:)")
    updated, count = pattern.subn(lambda match: f"{match.group(1)}/** {new.replace('*/', '* /')} */", source)
    if count != 1:
        raise ValueError(f"Expected one prop comment for {prop}, found {count}")
    return updated


def apply() -> dict[str, int]:  # noqa: C901
    official = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    components = build_api_index()["components"]
    updates: dict[str, dict[str, tuple[str, dict[str, str]]]] = {}
    for name, props in official.items():
        for row in components[name]["props"]:
            description = row["description"]
            if row["property"] in props and GENERIC.fullmatch(description):
                updates.setdefault(name, {})[row["property"]] = (description, props[row["property"]])
    for name, props in CURATED.items():
        for row in components[name]["props"]:
            prop = row["property"]
            if prop in props and GENERIC.fullmatch(row["description"]):
                en, zh = props[prop]
                updates.setdefault(name, {})[prop] = (row["description"], {"en-us": en, "zh-cn": zh})

    source_changes: dict[Path, str] = {}
    for name, props in updates.items():
        matches = list((PROJECT_ROOT / "src" / "props").rglob(f"{name}.ts"))
        if len(matches) != 1:
            raise ValueError(f"Expected one props source file for {name}, found {matches}")
        path = matches[0]
        source = path.read_text(encoding="utf-8")
        for prop, (old, translations) in props.items():
            try:
                source = replace_comment(source, prop, old, translations["en-us"])
            except ValueError as error:
                inherited = re.search(rf"interface {name}Props extends (\w+)Props", source)
                base = inherited.group(1).removesuffix("Base") if inherited else None
                if not base or prop not in updates.get(base, {}):
                    raise ValueError(f"{name}.{prop}: {error}") from error
        source_changes[path] = source

    catalog_changes: dict[Path, bytes] = {}
    for locale, key in (("zh_CN", "zh-cn"), ("en_US", "en-us")):
        path = LOCALE_PATH / locale / "LC_MESSAGES" / "docs.po"
        catalog = read_po(io.BytesIO(path.read_bytes()), locale=locale, domain="docs")
        for name, props in updates.items():
            for prop, (_, translations) in props.items():
                message = catalog.get(f"api.{name}.{prop}")
                if message is None:
                    # Extension descriptions are supplied by dedicated i18n maps.
                    if name == "SheetSwitcher":
                        continue
                    raise ValueError(f"Missing catalog message: api.{name}.{prop}")
                message.string = translations[key]
        output = io.BytesIO()
        write_po(output, catalog, width=76)
        catalog_changes[path] = output.getvalue()

    for path, source in source_changes.items():
        path.write_text(source, encoding="utf-8")
    for path, content in catalog_changes.items():
        path.write_bytes(content)
    return {"components": len(updates), "props": sum(map(len, updates.values()))}


def repair_stale_catalogs() -> int:
    """Refresh inherited API rows whose old catalog strings mask new metadata."""
    components = build_api_index()["components"]
    official = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    catalogs = {}
    paths = {}
    for locale, key in (("zh_CN", "zh-cn"), ("en_US", "en-us")):
        path = LOCALE_PATH / locale / "LC_MESSAGES" / "docs.po"
        catalogs[key] = read_po(io.BytesIO(path.read_bytes()), locale=locale, domain="docs")
        paths[key] = path

    changed = 0
    for name, component in components.items():
        for row in component["props"]:
            prop = row["property"]
            message_id = f"api.{name}.{prop}"
            en_message = catalogs["en-us"].get(message_id)
            if en_message is None or not GENERIC.fullmatch(en_message.string or ""):
                continue
            fallback_name = INHERITED.get(name, name)
            new_en = official.get(fallback_name, {}).get(prop, {}).get("en-us", row["description"])
            if GENERIC.fullmatch(new_en):
                raise ValueError(f"No useful English description for {message_id}")
            en_message.string = new_en
            zh_message = catalogs["zh-cn"].get(message_id)
            if zh_message is not None and re.search(r"Ant(?: Design| 设计).{0,40}配置", zh_message.string or ""):
                base_zh = catalogs["zh-cn"].get(f"api.{fallback_name}.{prop}")
                new_zh = (
                    official.get(fallback_name, {}).get(prop, {}).get("zh-cn")
                    or CUSTOM_ZH.get((name, prop))
                    or (base_zh.string if base_zh is not None and base_zh is not zh_message else "")
                )
                if not new_zh or re.search(r"Ant(?: Design| 设计).{0,40}配置", new_zh):
                    raise ValueError(f"No useful Chinese description for {message_id}")
                zh_message.string = new_zh
            changed += 1

    for key, catalog in catalogs.items():
        output = io.BytesIO()
        write_po(output, catalog, width=76)
        paths[key].write_bytes(output.getvalue())
    return changed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Update source comments and gettext catalogs")
    parser.add_argument("--repair-catalogs", action="store_true", help="Refresh inherited stale gettext entries")
    args = parser.parse_args()
    if args.repair_catalogs:
        print(json.dumps({"repaired": repair_stale_catalogs()}))
        return
    if args.apply:
        print(json.dumps(apply()))
        return
    official = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    components = build_api_index()["components"]
    candidates = [
        (name, row["property"])
        for name, props in official.items()
        for row in components[name]["props"]
        if row["property"] in props and GENERIC.fullmatch(row["description"])
    ]
    print(json.dumps({"props": len(candidates), "components": len({name for name, _ in candidates})}))


if __name__ == "__main__":
    main()
