import type { ThemeCfg } from "@antv/s2";
import merge from "lodash/merge";
import { isPlainObject } from "utils/funcs";

export const resolveSheetThemeFonts = (themeCfg: ThemeCfg, container: HTMLElement): ThemeCfg => {
    const resolved = merge({}, themeCfg);
    const families = new Map<string, string>();
    const resolve = (value: unknown) => {
        if (!isPlainObject(value)) return;
        for (const [key, entry] of Object.entries(value)) {
            if (key === "fontFamily" && typeof entry === "string" && entry.includes("var(")) {
                if (!families.has(entry)) {
                    const probe = container.ownerDocument.createElement("span");
                    probe.style.fontFamily = entry;
                    probe.style.display = "none";
                    container.appendChild(probe);
                    try {
                        const view = container.ownerDocument.defaultView;
                        if (!view) throw new Error("Sheet font resolution requires a browser document.");
                        families.set(entry, view.getComputedStyle(probe).fontFamily);
                    } finally {
                        probe.remove();
                    }
                }
                value[key] = families.get(entry);
            } else {
                resolve(entry);
            }
        }
    };
    // Canvas font shorthands do not resolve CSS custom properties.
    resolve(resolved);
    return resolved;
};
