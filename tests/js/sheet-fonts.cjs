const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");

const shared = ts.transpileModule(fs.readFileSync("src/utils/visualizationFonts.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, esModuleInterop: true },
}).outputText;
const sharedContext = { exports: {}, require };
vm.runInNewContext(shared, sharedContext);
const compiled = ts.transpileModule(fs.readFileSync("src/components/fragments/sheet/fonts.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, esModuleInterop: true },
}).outputText;
const context = {
    exports: {},
    require: (name) => (name === "utils/visualizationFonts" ? sharedContext.exports : require(name)),
};
vm.runInNewContext(compiled, context);
const { resolveSheetThemeFonts } = context.exports;

const families = {
    "var(--font-sans)": '"AlibabaSans", Arial, sans-serif',
    "var(--custom-font, serif)": '"Scoped Font", serif',
};
let attached = 0;
let removed = 0;
const container = {
    ownerDocument: {
        createElement: () => ({
            style: {},
            remove: () => removed++,
        }),
        defaultView: {
            getComputedStyle: (probe) => ({ fontFamily: families[probe.style.fontFamily] }),
        },
    },
    appendChild: () => attached++,
};
const original = {
    name: "default",
    theme: {
        rowCell: { text: { fontFamily: "var(--font-sans)", fontSize: 12 } },
        colCell: { bolderText: { fontFamily: "var(--font-sans)", fontWeight: 600 } },
        dataCell: {
            text: { fontFamily: "var(--custom-font, serif)" },
            minorText: { fontFamily: "Consolas" },
        },
    },
};
const resolved = resolveSheetThemeFonts(original, container);
assert.equal(resolved.theme.rowCell.text.fontFamily, families["var(--font-sans)"]);
assert.equal(resolved.theme.colCell.bolderText.fontFamily, families["var(--font-sans)"]);
assert.equal(resolved.theme.dataCell.text.fontFamily, families["var(--custom-font, serif)"]);
assert.equal(resolved.theme.dataCell.minorText.fontFamily, "Consolas");
assert.equal(resolved.theme.rowCell.text.fontSize, 12);
assert.equal(original.theme.rowCell.text.fontFamily, "var(--font-sans)");
assert.equal(attached, 2);
assert.equal(removed, 2);

families["var(--font-sans)"] = '"Nested Provider Font", sans-serif';
assert.equal(resolveSheetThemeFonts(original, container).theme.rowCell.text.fontFamily, families["var(--font-sans)"]);
assert.equal(attached, removed);
assert.equal(resolveSheetThemeFonts({ name: "dark" }, container).name, "dark");

const chartTheme = {
    axis: { labelFontFamily: "var(--font-sans)", titleFontFamily: "var(--font-sans)" },
    legendCategory: { itemLabelFontFamily: "var(--font-sans)", titleFontFamily: "Georgia" },
    legendContinuous: { handleLabelFontFamily: "var(--custom-font, serif)" },
    title: { titleFontFamily: "var(--font-sans)", subtitleFontFamily: "var(--font-sans)" },
    tooltip: { css: { "font-family": "var(--font-sans)" } },
    label: { fontFamily: "var(--font-sans)" },
    overrides: [{ fontFamily: "var(--custom-font, serif)" }],
};
const chartResolved = sharedContext.exports.resolveVisualizationFonts(chartTheme, container);
assert.equal(chartResolved.axis.labelFontFamily, families["var(--font-sans)"]);
assert.equal(chartResolved.legendCategory.itemLabelFontFamily, families["var(--font-sans)"]);
assert.equal(chartResolved.legendCategory.titleFontFamily, "Georgia");
assert.equal(chartResolved.legendContinuous.handleLabelFontFamily, families["var(--custom-font, serif)"]);
assert.equal(chartResolved.title.subtitleFontFamily, families["var(--font-sans)"]);
assert.equal(chartResolved.tooltip.css["font-family"], families["var(--font-sans)"]);
assert.equal(chartResolved.label.fontFamily, families["var(--font-sans)"]);
assert.equal(chartResolved.overrides[0].fontFamily, families["var(--custom-font, serif)"]);
assert.equal(chartTheme.axis.labelFontFamily, "var(--font-sans)");
assert.equal(attached, removed);

container.ownerDocument.defaultView.getComputedStyle = () => {
    throw new Error("computed style failed");
};
assert.throws(() => resolveSheetThemeFonts(original, container), /computed style failed/);
assert.equal(attached, removed);
