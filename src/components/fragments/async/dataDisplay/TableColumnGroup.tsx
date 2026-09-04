import React from "react";
import AntdTable from "antd/es/table";
import { TableColumnGroupProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Table.ColumnGroup */
const TableColumnGroup = (props: TableColumnGroupProps) => (
    <Compound component={AntdTable.ColumnGroup} dashProps={props} eventMode="none" />
);

export default TableColumnGroup;
