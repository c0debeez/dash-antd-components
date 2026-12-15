import React from "react";
import type { JsonTreeProps } from "props/utilities/JsonTree";
import type { Row } from "./model";

export function presentation(p: JsonTreeProps, zh: boolean) {
    const label = (name: string, en: string, cn: string) => p.labels?.[name] ?? (zh ? cn : en);
    function slot(name: keyof NonNullable<JsonTreeProps["styles"]>) {
        return {
            className: ["dac-json-tree-" + name, p.classNames?.[name]].filter(Boolean).join(" "),
            style: p.styles?.[name],
        };
    }
    return { label, slot };
}

type Slots = ReturnType<typeof presentation>;
function mark(value: string, query: string, { slot }: Slots) {
    if (!query) return value;
    const lower = value.toLowerCase(),
        needle = query.toLowerCase();
    const parts: React.ReactNode[] = [];
    let start = 0;
    for (let i = lower.indexOf(needle); i >= 0; i = lower.indexOf(needle, start)) {
        parts.push(
            value.slice(start, i),
            <mark key={i} {...slot("highlight")}>
                {value.slice(i, i + needle.length)}
            </mark>
        );
        start = i + needle.length;
    }
    return (
        <>
            {parts}
            {value.slice(start)}
        </>
    );
}

export function NodeValue({
    row,
    p,
    ui,
    query,
    open,
    edit,
}: {
    row: Row;
    p: JsonTreeProps;
    ui: Slots;
    query: string;
    open: boolean;
    edit?: () => void;
}) {
    const [full, setFull] = React.useState(false);
    const { slot, label } = ui;
    const { key, value, depth, count } = row;
    const array = Array.isArray(value);
    const object = value !== null && typeof value === "object";
    const type = value === null ? "null" : array ? "array" : typeof value;
    const limit = p.collapseStringsAfterLength ?? 120;
    const truncate = typeof value === "string" && limit && limit > 0 && value.length > limit;
    const shortened = truncate && !full && !query;
    const visible = shortened ? value.slice(0, limit) + "…" : value;
    const keyText = typeof key === "string" && p.showKeyQuotes ? JSON.stringify(key) : String(key);
    const text = typeof visible === "string" && p.showQuotes !== false ? JSON.stringify(visible) : String(visible);
    const kind = type === "string" || type === "boolean" || type === "number" ? type : "null";
    return (
        <>
            {(depth !== 0 || p.rootName !== false) && (
                <>
                    <span {...slot("key")}>{mark(keyText, p.searchTarget === "value" ? "" : query, ui)}</span>
                    <span className="dac-json-tree-separator">: </span>
                </>
            )}
            {object ? (
                <>
                    <span {...slot("bracket")}>
                        {array ? "[" : "{"}
                        {count && !open ? "…" : ""}
                        {array ? "]" : "}"}
                    </span>
                    {p.showItemCount !== false && (
                        <span {...slot("count")}>
                            {count} {label(count === 1 ? "item" : "items", count === 1 ? "item" : "items", "项")}
                        </span>
                    )}
                </>
            ) : (
                <span
                    {...slot("value")}
                    data-editable={!!edit}
                    onClick={
                        edit
                            ? (e) => {
                                  e.stopPropagation();
                                  edit();
                              }
                            : undefined
                    }
                >
                    <span {...slot(kind)}>{mark(text, p.searchTarget === "key" ? "" : query, ui)}</span>
                </span>
            )}
            {!!truncate && !query && (
                <button
                    type="button"
                    className="dac-json-tree-link"
                    onClick={(e) => {
                        e.stopPropagation();
                        setFull(!full);
                    }}
                >
                    {full ? label("showLess", "Show less", "收起") : label("showMore", "Show more", "展开")}
                </button>
            )}
            {p.showValueTypes && <span {...slot("typeBadge")}>{type}</span>}
        </>
    );
}
