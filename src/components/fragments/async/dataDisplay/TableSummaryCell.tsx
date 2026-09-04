import React from "react";
import AntdTable from "antd/es/table";
import { TableSummaryCellProps } from "props/shared/compound";
import { Compound } from "../../Compound";

/** Table.Summary.Cell */
const TableSummaryCell = (props: TableSummaryCellProps) => (
    <Compound component={AntdTable.Summary.Cell} dashProps={props} eventMode="none" />
);

export default TableSummaryCell;
