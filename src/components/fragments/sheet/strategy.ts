import { customMerge, type S2DataConfig, type S2Options } from "@antv/s2";
import { StrategyColCell, StrategyDataCell, StrategyDataSet } from "./strategy-runtime";

const createStrategyOptions = (dataCfg: S2DataConfig): S2Options => ({
    hierarchyType: "tree",
    dataCell: (viewMeta, spreadsheet) => new StrategyDataCell(viewMeta, spreadsheet),
    colCell: (node, spreadsheet, headerConfig) => new StrategyColCell(node, spreadsheet, headerConfig),
    dataSet: (spreadsheet) => new StrategyDataSet(spreadsheet),
    showDefaultHeaderActionIcon: false,
    style: {
        colCell: {
            hideValue: dataCfg.fields.values?.length === 1,
        },
    },
    interaction: {
        autoResetSheetStyle: true,
        brushSelection: false,
        selectedCellMove: false,
        multiSelection: false,
        rangeSelection: false,
    },
    tooltip: {
        operation: {
            hiddenColumns: true,
        },
    },
});

export const resolveStrategyOptions = (dataCfg: S2DataConfig, options: S2Options): S2Options =>
    customMerge(createStrategyOptions(dataCfg), options);
