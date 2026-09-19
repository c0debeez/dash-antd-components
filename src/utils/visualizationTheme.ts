import type { GlobalToken } from "antd";
import { isDarkColor } from "./theme";

export type VisualizationColorScheme = "light" | "dark";

/** Resolve a visualization color scheme from the active Ant Design token set. */
export const getVisualizationColorScheme = (token: Pick<GlobalToken, "colorBgBase">): VisualizationColorScheme =>
    isDarkColor(token.colorBgBase) ? "dark" : "light";

/** Shared token subset used to invalidate visualization renderers on theme changes. */
export const getVisualizationThemeSignal = (token: GlobalToken) => ({
    scheme: getVisualizationColorScheme(token),
    colorPrimary: token.colorPrimary,
    colorBgBase: token.colorBgBase,
    colorBgContainer: token.colorBgContainer,
    colorText: token.colorText,
    colorBorder: token.colorBorder,
    fontFamily: token.fontFamily,
});
