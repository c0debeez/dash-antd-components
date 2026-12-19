import palettes from "../../../dash_antd_components/chart-palettes.json";

function tint(color: string, background: string) {
    const channels = [1, 3, 5].map((i) => {
        const channel = parseInt(color.slice(i, i + 2), 16);
        const base = parseInt(background.slice(i, i + 2), 16);
        return Math.round(0.68 * channel + 0.32 * base)
            .toString(16)
            .padStart(2, "0");
    });
    return "#" + channels.join("").toUpperCase();
}

export function getChartTheme(name: string, dark: boolean) {
    // Preserve G2's own theme names and any custom registrations.
    if (!Object.prototype.hasOwnProperty.call(palettes, name)) return name;
    const { background, text, secondary, grid, baseline, colors } =
        palettes[name as keyof typeof palettes][dark ? "dark" : "light"];
    const academic = name === "academy";
    return {
        color: colors[0],
        category10: colors,
        category20: [
            ...colors,
            ...colors.map((color) => tint(color, background === "transparent" ? grid : background)),
        ],
        view: { viewFill: background },
        title: { titleFill: text, subtitleFill: secondary },
        axis: {
            labelFill: secondary,
            labelOpacity: 1,
            titleFill: text,
            titleOpacity: 1,
            lineStroke: baseline,
            tickStroke: baseline,
            gridStroke: grid,
            gridStrokeOpacity: 1,
            gridLineDash: academic || name === "amber" ? [0, 0] : [3, 3],
            ...(academic ? { line: true, tickLength: 4, titleFontWeight: "bold" } : {}),
        },
        legendCategory: { itemLabelFill: text, itemValueFill: secondary, titleFill: text },
        legendContinuous: { labelFill: secondary, titleFill: text },
        label: { fill: text, connectorStroke: secondary },
    };
}
