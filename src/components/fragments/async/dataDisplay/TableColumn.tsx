import React from "react";
import AntdTable from "antd/es/table";
import { TableColumnProps } from "props/shared/compound";
import { normalizeRenderProp, renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath } from "utils/dash3";
import { Compound } from "../../Compound";

/** Table.Column */
const TableColumn = (props: TableColumnProps) => {
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const normalizeSlot = (name: string) => {
        const value = resolved[name];
        if (typeof value === "function") {
            resolved[name] = normalizeRenderProp(value, [...componentPath, "props", name]);
        } else if (value !== undefined && value !== null) {
            resolved[name] = renderDashSlotAtPath(value as React.ReactNode, [...componentPath, "props", name]);
        }
    };

    ["title", "filterDropdown", "filterIcon", "sortIcon"].forEach(normalizeSlot);
    if (typeof resolved.render === "function") {
        resolved.render = normalizeRenderProp(resolved.render, [...componentPath, "props", "render"]);
    }

    return <Compound component={AntdTable.Column} dashProps={resolved} eventMode="none" />;
};

export default TableColumn;
