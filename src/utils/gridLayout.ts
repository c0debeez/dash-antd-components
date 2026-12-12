import React from "react";
import { bottom, type Compactor, type Layout, type LayoutItem } from "react-grid-layout";
import type { GridLayoutItem } from "props/extensions/GridLayout";
import { getChildProps } from "./dash3";

export function panelKeys(children: React.ReactNode[], itemKeys?: string[]) {
    const keys = children.map((child, index) => {
        if (itemKeys) return itemKeys[index];
        if (React.isValidElement<{ id?: string; componentPath?: unknown }>(child)) {
            const id = child.props.id ?? (getChildProps(child) as { id?: unknown } | undefined)?.id;
            if (typeof id === "string") return id;
        }
        return String(index);
    });
    if (
        (itemKeys && itemKeys.length !== children.length) ||
        keys.some((key) => !key) ||
        new Set(keys).size !== keys.length
    ) {
        throw new Error(
            "GridLayout requires one unique, non-empty string key per child. Provide itemKeys for dynamic panels."
        );
    }
    return keys;
}

// Preserve authored constraints, but never publish engine flags or callbacks.
export function publicLayout(layout: Layout, authored: GridLayoutItem[]): GridLayoutItem[] {
    const originals = new Map(authored.map((item) => [item.i, item]));
    return layout.map(({ i, x, y, w, h }) => ({ ...originals.get(i), i, x, y, w, h }));
}

export function arrangePanels(keys: string[], source: Layout, cols: number, compactor: Compactor) {
    const byKey = new Map(source.map((item) => [item.i, item]));
    const existing = source.filter((item) => keys.includes(item.i));
    const start = bottom(existing);
    const span = Math.max(1, Math.floor(cols / 3));
    let next = 0;
    const items: LayoutItem[] = keys.map((i) => {
        const item = byKey.get(i);
        if (item) {
            const w = Math.min(cols, item.w);
            return { ...item, w, x: Math.max(0, Math.min(cols - w, item.x)) };
        }
        const perRow = Math.floor(cols / span);
        const index = next++;
        return { i, x: (index % perRow) * span, y: start + Math.floor(index / perRow) * 3, w: span, h: 3 };
    });
    return compactor.compact(items, cols);
}
