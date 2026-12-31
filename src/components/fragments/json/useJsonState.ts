import { useMemo, useState } from "react";
import type { JsonTreeProps } from "props/utilities/JsonTree";
import type { JsonViewerProps } from "props/utilities/JsonViewer";
import { useDashEventPublisher } from "utils/dashEvents";
import { resolveProp } from "utils/funcs";
import { expansionKeys, pointer, type Info, type Row } from "./model";

type Props = JsonTreeProps | JsonViewerProps;
type Branch = Info & Pick<Row, "id" | "isLeaf">;
const locationOf = (row?: Info) =>
    row ? { path: row.path, pathSegments: row.pathSegments } : { all: true, path: "", pathSegments: [] };
export const info = ({ key, path, pathSegments, value }: Info): Info => ({ key, path, pathSegments, value });

export function keyComparator(sortKeys: Props["sortKeys"]) {
    if (sortKeys === true) return (a: string, b: string) => a.localeCompare(b);
    const compare = resolveProp(sortKeys);
    return typeof compare === "function" ? (a: string, b: string) => Number(compare(a, b)) || 0 : undefined;
}

export function useJsonState(p: Props, source: "jsonTree" | "jsonViewer", feedback: (ok: boolean) => void) {
    const {
        data,
        expandedKeys,
        defaultExpandDepth = 1,
        defaultExpandAll,
        allExpanded,
        groupArraysAfterLength,
        setProps,
    } = p;
    const { emit, emitLazy } = useDashEventPublisher(source, p.events, setProps);
    const [local, setLocal] = useState<string[]>();
    const [pages, setPages] = useState<Record<string, number>>({});
    const viewer = source === "jsonViewer";
    const [pageSource, setPageSource] = useState(viewer ? data : undefined);
    if (viewer && !Object.is(pageSource, data)) {
        setPageSource(data);
        setPages({});
    }
    const locked = allExpanded || p.expandable === false;
    const selected = p.selectedPath ? pointer(p.selectedPath) : null;
    const keys = useMemo(() => {
        // Viewer can open branches as they are visited. Ant Tree needs every key up front.
        if (allExpanded) return viewer ? [] : expansionKeys(data, { groupArraysAfterLength });
        return (
            expandedKeys ??
            local ??
            expansionKeys(data, { groupArraysAfterLength }, defaultExpandAll ? Infinity : defaultExpandDepth)
        );
    }, [data, groupArraysAfterLength, defaultExpandDepth, defaultExpandAll, expandedKeys, local, allExpanded, viewer]);

    function change(open: boolean, row?: Branch, searchOverride?: (next: string[]) => void) {
        if (locked || row?.isLeaf) return;
        let next: string[];
        if (row) next = open ? [...keys, row.id] : keys.filter((key) => key !== row.id);
        else if (open) next = expansionKeys(data, { groupArraysAfterLength });
        else next = viewer ? [""] : [];
        if (searchOverride) searchOverride(next);
        else {
            setLocal(next);
            setProps?.({ expandedKeys: next });
        }
        emit(open ? "expand" : "collapse", "interaction", locationOf(row));
    }
    function more(row: Pick<Row, "moreKey" | "id">) {
        const key = row.moreKey ?? row.id;
        setPages((prev) => ({ ...prev, [key]: (prev[key] ?? 0) + 1 }));
    }
    function select(row: Info) {
        if (selected !== row.path) setProps?.({ selectedPath: row.pathSegments });
        emitLazy("click", "selection", () =>
            viewer
                ? {
                      ...locationOf(row),
                      ...(row.value === null || typeof row.value !== "object" ? { value: row.value } : {}),
                  }
                : info(row)
        );
    }
    async function copy(row?: Info) {
        try {
            await navigator.clipboard.writeText(JSON.stringify(row ? row.value : data, null, p.copyIndent ?? 2));
        } catch {
            feedback(false);
            return;
        }
        emitLazy("copy", "interaction", () =>
            viewer
                ? locationOf(row)
                : row
                  ? info(row)
                  : { value: data, path: "", pathSegments: [], key: p.rootName || "root" }
        );
        feedback(true);
    }
    const height = p.height == null ? p.maxHeight : Math.min(p.height, p.maxHeight ?? p.height);
    return { keys, locked, selected, pages, height, change, more, select, copy, emitLazy };
}
