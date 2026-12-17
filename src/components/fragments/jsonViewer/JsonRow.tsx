import React, { useState } from "react";
import { CopyOutlined, DownOutlined, RightOutlined } from "@ant-design/icons";
import type { JsonViewerProps } from "props/utilities/JsonViewer";
import type { ViewerRow } from "./rows";

import { presentation as jsonPresentation } from "../json/presentation";

export const presentation = (p: JsonViewerProps, zh: boolean) => jsonPresentation(p, zh, "dac-json-viewer-");

type RowProps = {
    row: ViewerRow;
    p: JsonViewerProps;
    ui: ReturnType<typeof presentation>;
    selected: boolean;
    choose: () => void;
    toggle: () => void;
    copy: () => void;
};

function scalar(value: unknown, slot: RowProps["ui"]["slot"], quotes: boolean) {
    const kind = typeof value;
    const type = kind === "number" || kind === "boolean" || kind === "string" ? kind : "null";
    const text = typeof value === "string" ? JSON.stringify(value) : String(value);
    return (
        <span {...slot("value")}>
            <span {...slot(type)}>{type === "string" && !quotes ? text.slice(1, -1) : text}</span>
        </span>
    );
}

export default function JsonRow({ row, p, ui: { slot, label }, selected, choose, toggle, copy }: RowProps) {
    const [full, setFull] = useState(false);
    const { kind, depth, value, open, count, path } = row;
    const node = kind === "node";
    const close = kind === "close";
    const array = Array.isArray(value);
    const collection = value !== null && typeof value === "object";
    const type = value === null ? "null" : array ? "array" : typeof value;
    const limit = p.collapseStringsAfterLength ?? 120;
    const long = typeof value === "string" && limit && limit > 0 && value.length > limit;
    const highlight = node || close ? p.highlightItems?.[path] : undefined;
    const base = slot("row");
    const mark = highlight ? slot("highlight") : undefined;
    const copyLabel = label("copy", "Copy", "复制");
    const toggleLabel = open ? label("collapse", "Collapse", "折叠") : label("expand", "Expand", "展开");
    const more = label("more", "Show more", "加载更多");
    const indent = Math.max(0, p.indentWidth ?? 20);
    const activate = (event: React.MouseEvent) => {
        if (close || (event.target as Element).closest("button") || !window.getSelection()?.isCollapsed) return;
        choose();
    };
    return (
        <div
            className={[base.className, mark?.className].filter(Boolean).join(" ")}
            style={{ ...base.style, ...mark?.style }}
            tabIndex={-1}
            data-path={node ? path : undefined}
            data-index={row.index}
            data-selected={selected || undefined}
            data-highlight={highlight}
            data-kind={kind}
            data-type={node ? type : undefined}
            onClick={activate}
        >
            {p.showLineNumbers && (
                <span {...slot("lineNumber")} aria-hidden>
                    {row.index}
                </span>
            )}
            <span
                {...slot("indentGuide")}
                aria-hidden
                style={{ width: indent * depth, ...slot("indentGuide").style }}
            />
            {row.canToggle ? (
                <button
                    type="button"
                    {...slot("toggle")}
                    aria-expanded={open}
                    aria-label={toggleLabel + " " + (row.label ?? path)}
                    onClick={toggle}
                >
                    {open ? <DownOutlined /> : <RightOutlined />}
                </button>
            ) : (
                <span className="dac-json-viewer-space" />
            )}
            {kind === "more" ? (
                <button type="button" {...slot("ellipsis")} onClick={choose}>
                    {more} ({row.remaining})
                </button>
            ) : kind === "group" ? (
                <span {...slot("count")}>{row.label}</span>
            ) : close ? (
                <span {...slot("bracket")}>{array ? "]" : "}"}</span>
            ) : (
                <>
                    {row.showKey && (
                        <>
                            <span {...slot("key")}>
                                {depth && p.showKeyQuotes !== false ? JSON.stringify(row.key) : row.key}
                            </span>
                            {": "}
                        </>
                    )}
                    {collection ? (
                        <span {...slot("bracket")}>
                            {array ? "[" : "{"}
                            {!open &&
                                count > 0 &&
                                (row.canToggle ? (
                                    <button
                                        type="button"
                                        {...slot("ellipsis")}
                                        onClick={toggle}
                                        aria-label={toggleLabel + " " + path}
                                        tabIndex={-1}
                                    >
                                        ...
                                    </button>
                                ) : (
                                    "..."
                                ))}
                            {!open && (array ? "]" : "}")}
                        </span>
                    ) : (
                        scalar(
                            long && !full && typeof value === "string" ? value.slice(0, Number(limit)) + "…" : value,
                            slot,
                            p.showQuotes !== false
                        )
                    )}
                </>
            )}
            {row.comma && ","}
            {node && long && (
                <button type="button" {...slot("ellipsis")} onClick={() => setFull(!full)}>
                    {full ? label("less", "Show less", "收起") : more}
                </button>
            )}
            {node && collection && p.showItemCount !== false && (
                <span {...slot("count")}>
                    {count} {label(count === 1 ? "item" : "items", count === 1 ? "item" : "items", "项")}
                </span>
            )}
            {node && p.showValueTypes && <span {...slot("typeBadge")}>{type}</span>}
            {node && p.copyable !== false && (
                <button type="button" {...slot("copyButton")} title={copyLabel} aria-label={copyLabel} onClick={copy}>
                    <CopyOutlined />
                </button>
            )}
        </div>
    );
}
