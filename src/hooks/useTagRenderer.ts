import { useCallback, useRef, type ReactNode } from "react";
import { renderDashSlotAtPath } from "utils/antd";
import { isPlainObject } from "utils/funcs";

/** Preserve each selected tag's Dash slot when tags are reordered or removed. */
export function useTagRenderer(renderer: unknown) {
    const keys = useRef(new Map<string, number>());
    const render = useCallback(
        (...args: unknown[]) => {
            if (typeof renderer !== "function") return undefined;
            const value = isPlainObject(args[0]) ? args[0].value : undefined;
            const identity = `${typeof value}:${String(value)}`;
            let index = keys.current.get(identity);
            if (index === undefined) {
                index = keys.current.size;
                keys.current.set(identity, index);
            }
            return renderDashSlotAtPath(renderer(...args) as ReactNode, undefined, index);
        },
        [renderer]
    );
    return typeof renderer === "function" ? render : undefined;
}
