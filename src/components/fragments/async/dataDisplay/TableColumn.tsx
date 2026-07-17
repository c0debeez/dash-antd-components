import React from "react";
import AntdTable from "antd/es/table";
import { TableColumnProps } from "props/compound";
import { Compound } from "../../Compound";
/** Table.Column */
const TableColumn = (props: TableColumnProps) => (
    <Compound component={AntdTable.Column} dashProps={props} eventMode="none" />
);
export default TableColumn;
