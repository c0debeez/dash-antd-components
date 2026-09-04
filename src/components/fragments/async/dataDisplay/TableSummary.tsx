import React from "react";
import AntdTable from "antd/es/table";
import { TableSummaryProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Table.Summary */
const TableSummary = (props: TableSummaryProps) => (
    <Compound component={AntdTable.Summary} dashProps={props} eventMode="none" />
);

export default TableSummary;
