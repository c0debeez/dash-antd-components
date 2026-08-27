import {
    ColCell,
    CustomGridPivotDataSet,
    DataCell,
    EMPTY_EXTRA_FIELD_PLACEHOLDER,
    EXTRA_FIELD,
    drawCustomContent,
    i18n,
    safeJsonParse,
} from "@antv/s2";

// Keep these subclasses as native JavaScript classes. The project's default
// TypeScript ES5 emit cannot call the native S2 base classes with super.apply().
export class StrategyDataCell extends DataCell {
    drawTextShape() {
        if (this.isMultiData()) {
            drawCustomContent(this);
            return;
        }
        super.drawTextShape();
    }
}

export class StrategyColCell extends ColCell {
    drawTextShape() {
        const meta = this.getMeta();
        const value = safeJsonParse(meta?.value);
        if (!Array.isArray(value)) {
            super.drawTextShape();
            return;
        }

        const { formattedValue } = this.getFormattedFieldValue();
        const displayValues = formattedValue !== meta?.value ? [[formattedValue]] : [value];
        drawCustomContent(this, { values: displayValues }, false);
    }
}

export class StrategyDataSet extends CustomGridPivotDataSet {
    getExistValuesByDataItem(data) {
        const result = Object.keys(data).filter((key) => {
            const value = data[key];
            return typeof value === "object" && value !== null && !Array.isArray(value);
        });
        if (result.length === 0) result.push(EMPTY_EXTRA_FIELD_PLACEHOLDER);
        return result;
    }

    processDataCfg(dataCfg) {
        const updatedDataCfg = super.processDataCfg(dataCfg);
        return {
            ...updatedDataCfg,
            meta: this.processMeta(dataCfg.meta, i18n("数值")),
            fields: {
                ...updatedDataCfg.fields,
                rows: [...(dataCfg.fields.rows ?? []), EXTRA_FIELD],
            },
        };
    }
}
