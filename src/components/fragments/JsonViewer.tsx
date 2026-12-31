import React, { useContext, useMemo, useRef, useState } from "react";
import ConfigProvider from "antd/es/config-provider";
import theme from "antd/es/theme";
import { getCodeFontFamily } from "utils/fonts";
import { useResizeObserver } from "utils/useResizeObserver";
import { CopyOutlined, ExpandAltOutlined, ShrinkOutlined } from "@ant-design/icons";
import type { JsonViewerProps } from "props/utilities/JsonViewer";
import { getLoadingState, stringifyId } from "utils/dash3";
import { useJsonState, keyComparator } from "./json/useJsonState";
import { buildRows, type ViewerRow } from "./jsonViewer/rows";
import JsonRow, { presentation } from "./jsonViewer/JsonRow";
import "./JsonViewer.css";

export default function JsonViewer(p: JsonViewerProps) {
    const { data, allExpanded, expandable, sortKeys, rootName, groupArraysAfterLength, maxDisplayLength } = p;
    const { token: t } = theme.useToken();
    const cfg = useContext(ConfigProvider.ConfigContext);
    const ui = presentation(p, (p.lang ?? cfg.locale?.locale ?? "en").startsWith("zh"));
    const { label, slot } = ui;
    const [status, setStatus] = useState("");
    const [top, setTop] = useState(0);
    const viewport = useRef<HTMLDivElement>(null);
    const { keys, pages, height, selected, locked, change, more, select, copy } = useJsonState(p, "jsonViewer", (ok) =>
        setStatus(ok ? label("copied", "Copied", "已复制") : label("copyFailed", "Copy failed", "复制失败"))
    );
    const rows = useMemo(() => {
        return buildRows(data, {
            expanded: new Set(keys),
            pages,
            sort: keyComparator(sortKeys),
            props: { sortKeys, rootName, groupArraysAfterLength, maxDisplayLength, expandable, allExpanded },
        });
    }, [data, keys, pages, sortKeys, rootName, groupArraysAfterLength, maxDisplayLength, expandable, allExpanded]);
    function choose(row: ViewerRow) {
        if (row.kind === "more") more(row);
        else if (row.kind === "group") change(!row.open, row);
        else if (row.kind === "node") select(row);
    }
    const { componentSize } = ConfigProvider.useConfig();
    const size = p.size ?? (componentSize === "medium" ? "middle" : componentSize) ?? "middle";
    const lineHeight = { small: t.controlHeightSM, middle: t.controlHeight, large: t.controlHeightLG }[size];
    const virtual = p.virtual !== false && height != null && height > 0;
    const [viewportHeight, setViewportHeight] = useState(0);
    useResizeObserver(
        () => viewport.current,
        ({ contentRect }) => setViewportHeight(contentRect.height),
        [],
        virtual
    );
    const visible = virtual ? Math.ceil((viewportHeight || height) / lineHeight) + 10 : rows.length;
    const start = virtual ? Math.max(0, Math.min(rows.length - visible, Math.floor(top / lineHeight) - 5)) : 0;
    const end = Math.min(rows.length, start + visible);
    function navigate(event: React.KeyboardEvent<HTMLDivElement>) {
        const element = (event.target as HTMLElement).closest<HTMLElement>("[data-index]");
        const index = Number(element?.dataset.index || 1) - 1;
        const row = rows[index];
        if (!row) return;
        let target = index;
        switch (event.key) {
            case "ArrowDown":
                target = index + 1;
                break;
            case "ArrowUp":
                target = index - 1;
                break;
            case "Home":
                target = 0;
                break;
            case "End":
                target = rows.length - 1;
                break;
            case "ArrowLeft":
                if (row.canToggle && row.open) change(false, row);
                else target = rows.findIndex((r) => r.id === row.parentId);
                break;
            case "ArrowRight":
                if (row.canToggle && !row.open) change(true, row);
                else if (row.open) target = index + 1;
                break;
            case "Enter":
            case " ":
                if ((event.target as HTMLElement).closest("button")) return;
                choose(row);
                break;
            default:
                return;
        }
        event.preventDefault();
        if (target === index || !rows[target]) return;
        const box = viewport.current;
        if (box && (target < start || target >= end)) {
            box.scrollTop = target * lineHeight;
            setTop(box.scrollTop);
        }
        requestAnimationFrame(() =>
            viewport.current?.querySelector<HTMLElement>('[data-index="' + (target + 1) + '"]')?.focus()
        );
    }
    const root = slot("root");
    const attrs = Object.fromEntries(Object.entries(p).filter(([k]) => k.startsWith("aria-") || k.startsWith("data-")));
    const styles = {
        "--jv-height": lineHeight + "px",
        "--jv-indent": Math.max(1, p.indentWidth ?? 20) + "px",
        "--jv-guide": p.showLine === false || p.indentWidth === 0 ? "transparent" : t.colorBorderSecondary,
        "--jv-hover": t.controlItemBgHover,
        "--jv-active": t.controlItemBgActive,
        "--jv-muted": t.colorTextTertiary,
        "--jv-types": t.colorFillSecondary,
        "--jv-number": t.colorInfoText,
        "--jv-string": t.colorSuccessText,
        "--jv-bool": t.colorWarningText,
        "--jv-line": t.colorTextQuaternary,
        "--jv-digits": String(rows.length).length + "ch",
        "--jv-added": t.colorSuccessBg,
        "--jv-removed": t.colorErrorBg,
        "--jv-changed": t.colorWarningBg,
        background: t.colorBgContainer,
        color: t.colorText,
        fontFamily: getCodeFontFamily(t),
        fontSize: { small: t.fontSizeSM, middle: t.fontSize, large: t.fontSizeLG }[size],
        borderRadius: t.borderRadiusLG,
        border: p.bordered === false ? undefined : "1px solid " + t.colorBorderSecondary,
        ...root.style,
        ...p.style,
    } as React.CSSProperties;
    const bulk = !locked && p.showExpandAll;
    const copyAll = p.copyable !== false && p.showCopyAll !== false;
    const expand = label("expandAll", "Expand all", "全部展开"),
        collapse = label("collapseAll", "Collapse all", "全部折叠"),
        copyTitle = label("copyAll", "Copy all", "复制全部");
    return (
        <div
            {...attrs}
            data-dac-json-viewer=""
            id={p.id == null ? undefined : stringifyId(p.id)}
            style={styles}
            className={["dac-json-viewer", root.className, p.className].filter(Boolean).join(" ")}
            role={p.role}
            tabIndex={p.tabIndex}
            lang={p.lang}
            dir={p.dir}
            hidden={p.hidden}
            data-dash-is-loading={getLoadingState(p.loading_state) || undefined}
        >
            {(bulk || copyAll) && (
                <div {...slot("toolbar")}>
                    {bulk && (
                        <>
                            <button type="button" title={expand} aria-label={expand} onClick={() => change(true)}>
                                <ExpandAltOutlined />
                            </button>
                            <button type="button" title={collapse} aria-label={collapse} onClick={() => change(false)}>
                                <ShrinkOutlined />
                            </button>
                        </>
                    )}
                    {copyAll && (
                        <button
                            type="button"
                            {...slot("copyButton")}
                            title={copyTitle}
                            aria-label={copyTitle}
                            onClick={() => copy()}
                        >
                            <CopyOutlined />
                        </button>
                    )}
                </div>
            )}
            <div role="status" className="dac-json-viewer-status" key={status} onAnimationEnd={() => setStatus("")}>
                {status}
            </div>
            <div
                {...slot("content")}
                style={{ height: p.height, maxHeight: p.maxHeight, ...slot("content").style }}
                ref={viewport}
                tabIndex={0}
                onKeyDown={navigate}
                onScroll={virtual ? (e) => setTop(e.currentTarget.scrollTop) : undefined}
            >
                <div
                    style={{
                        minWidth: "100%",
                        width: "max-content",
                        paddingTop: start * lineHeight,
                        paddingBottom: (rows.length - end) * lineHeight,
                    }}
                >
                    {rows.slice(start, end).map((row) => (
                        <JsonRow
                            key={row.id}
                            row={row}
                            p={p}
                            ui={ui}
                            selected={row.kind === "node" && selected === row.path}
                            choose={() => choose(row)}
                            toggle={() => change(!row.open, row)}
                            copy={() => copy(row)}
                        />
                    ))}
                </div>
            </div>
        </div>
    );
}
