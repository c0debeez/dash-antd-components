import cloneDeep from "lodash/cloneDeep";
import isPlainObject from "lodash/isPlainObject";

/** Resolve scoped CSS variables before font families cross the Canvas boundary. */
export const resolveVisualizationFonts = <T>(configuration: T, container: HTMLElement): T => {
    const resolved = cloneDeep(configuration);
    const families = new Map<string, string>();
    const resolve = (value: unknown) => {
        if (Array.isArray(value)) {
            value.forEach(resolve);
            return;
        }
        if (!isPlainObject(value)) return;
        for (const [key, entry] of Object.entries(value as Record<string, unknown>)) {
            if (
                (key.endsWith("FontFamily") || key === "fontFamily" || key === "font-family") &&
                typeof entry === "string" &&
                entry.includes("var(")
            ) {
                if (!families.has(entry)) {
                    const probe = container.ownerDocument.createElement("span");
                    probe.style.fontFamily = entry;
                    probe.style.display = "none";
                    container.appendChild(probe);
                    try {
                        const view = container.ownerDocument.defaultView;
                        if (!view) throw new Error("Visualization font resolution requires a browser document.");
                        families.set(entry, view.getComputedStyle(probe).fontFamily);
                    } finally {
                        probe.remove();
                    }
                }
                (value as Record<string, unknown>)[key] = families.get(entry);
            } else {
                resolve(entry);
            }
        }
    };
    resolve(resolved);
    return resolved;
};
