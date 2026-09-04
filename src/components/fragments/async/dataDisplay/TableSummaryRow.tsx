import React from "react";
import AntdTable from "antd/es/table";
import { TableSummaryRowProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Table.Summary.Row */
const TableSummaryRow = (props: TableSummaryRowProps) => (
    <Compound component={AntdTable.Summary.Row} dashProps={props} eventMode="none" />
);

export default TableSummaryRow;
