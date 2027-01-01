import React from "react";
import Button from "antd/es/button";
import { isPlainObject } from "utils/funcs";
import type { TableProps } from "props/dataDisplay/Table";

// Plain tables never request the value-display chunk.
const Badge = React.lazy(() => import(/* webpackChunkName: "async-table-values" */ "antd/es/badge"));
const Tag = React.lazy(() => import(/* webpackChunkName: "async-table-values" */ "antd/es/tag"));

type Row = Record<string, unknown>;
export type RowActions = {
    key: (record: Row, index: number) => React.Key | undefined;
    emit: (action: NonNullable<TableProps["rowAction"]>) => void;
};

/** Built-in cells render text only. Dash slots and named render functions use the normal column pipeline. */
export function cellRenderer(column: Row, row: RowActions) {
    const { renderType, actions, valueEnum } = column;
    if (renderType === "actions" && Array.isArray(actions)) {
        const buttons = actions
            .filter(isPlainObject)
            .filter((item) => typeof item.key === "string" && item.key && typeof item.label === "string");
        return (_: unknown, record: Row, index: number) => {
            const key = row.key(record, index);
            const valid = typeof key === "string" || (typeof key === "number" && Number.isFinite(key));
            return buttons.map((item) => (
                <Button
                    key={String(item.key)}
                    type="link"
                    size="small"
                    danger={item.danger === true}
                    disabled={!valid || item.disabled === true}
                    onClick={(event) => {
                        event.stopPropagation();
                        if (valid) row.emit({ action: String(item.key), rowKey: key, timestamp: Date.now() });
                    }}
                >
                    {String(item.label)}
                </Button>
            ));
        };
    }
    if (renderType !== "badge" && renderType !== "tag") return undefined;
    return function renderValue(value: unknown) {
        const raw = value == null ? "" : String(value);
        const entry =
            isPlainObject(valueEnum) && Object.prototype.hasOwnProperty.call(valueEnum, raw)
                ? valueEnum[raw]
                : undefined;
        if (!isPlainObject(entry)) return raw;
        const text = typeof entry.text === "string" ? entry.text : raw;
        if (renderType === "tag")
            return <Tag color={typeof entry.color === "string" ? entry.color : undefined}>{text}</Tag>;
        const { status } = entry;
        return (
            <Badge
                status={
                    status === "success" || status === "error" || status === "warning" || status === "processing"
                        ? status
                        : "default"
                }
                text={text}
            />
        );
    };
}
