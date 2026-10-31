import type { ThemeCfg } from "@antv/s2";
import { resolveVisualizationFonts } from "utils/visualizationFonts";

export const resolveSheetThemeFonts = (themeCfg: ThemeCfg, container: HTMLElement): ThemeCfg =>
    resolveVisualizationFonts(themeCfg, container);
