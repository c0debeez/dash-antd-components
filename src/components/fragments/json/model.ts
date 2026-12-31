import type { JsonDisplayProps } from "props/shared/json";

export type Value = null | boolean | number | string | Value[] | { [key: string]: Value };
export type TreeOptions = Pick<JsonDisplayProps, "groupArraysAfterLength" | "maxDisplayLength" | "sortKeys"> & {
    rootName?: string | false;
    searchMode?: "highlight" | "filter";
    searchTarget?: "key" | "value" | "both";
};
export type Path = (string | number)[];
export type Info = {
    path: string;
    pathSegments: Path;
    key: string | number;
    value: Value;
};

export type Row = Info & {
    id: string;
    kind: "node" | "group" | "more";
    depth: number;
    count: number;
    children?: Row[];
    isLeaf: boolean;
    label?: string;
    moreKey?: string;
    remaining?: number;
    index: number;
};

export function pointer(path: Path): string {
    return path.map((key) => "/" + String(key).replace(/~/g, "~0").replace(/\//g, "~1")).join("");
}

type Options = {
    expanded: Pick<ReadonlySet<string>, "has">;
    pages: Record<string, number>;
    query: string;
    sort?: (a: string, b: string) => number;
    props: TreeOptions;
};

function limit(value: number | false = 100): number {
    return value !== false && Number.isFinite(value) && value >= 1 ? Math.floor(value) : Infinity;
}

// Synthetic IDs never start with "/" and cannot collide with a JSON pointer.
function groupId(path: string, start: number) {
    return `group:${start}:${path}`;
}

export function expansionKeys(data: Info["value"], props: TreeOptions, depth = Infinity): string[] {
    const keys: string[] = [];
    const size = limit(props.groupArraysAfterLength);

    function visit(value: Info["value"], path: string, level: number) {
        if (level >= depth || value === null || typeof value !== "object") return;
        if (Array.isArray(value)) {
            if (!value.length) return;
            keys.push(path);
            if (level + 1 >= depth) return;
            const grouped = value.length > size;
            const childLevel = level + (grouped ? 2 : 1);
            for (let start = 0; start < value.length; start += size) {
                if (grouped) keys.push(groupId(path, start));
                if (childLevel >= depth) continue;
                const end = Math.min(start + size, value.length);
                for (let i = start; i < end; i++) {
                    visit(value[i], path + "/" + i, childLevel);
                }
            }
        } else {
            const names = Object.keys(value);
            if (!names.length) return;
            keys.push(path);
            if (level + 1 >= depth) return;
            for (const name of names) {
                visit(value[name], path + pointer([name]), level + 1);
            }
        }
    }

    visit(data, "", 0);
    return keys;
}

export function buildTree(
    data: Info["value"],
    { expanded, pages, query, sort, props }: Options
): { rows: Row[]; keys: string[]; autoKeys: string[] } {
    const size = limit(props.groupArraysAfterLength);
    const pageSize = limit(props.maxDisplayLength);
    const needle = query.toLowerCase();
    const filtering = needle && props.searchMode === "filter";
    const auto = new Set<string>();
    const rootName = props.rootName ?? "root";

    function matches(row: Row) {
        if (row.kind !== "node") return false;
        const keyVisible = row.depth > 0 || rootName !== false;
        return (
            (keyVisible && props.searchTarget !== "value" && String(row.key).toLowerCase().includes(needle)) ||
            (props.searchTarget !== "key" &&
                (row.value === null || typeof row.value !== "object") &&
                String(row.value).toLowerCase().includes(needle))
        );
    }

    function node(info: Info, depth: number): Row {
        const { value } = info;
        const array = Array.isArray(value);
        const names = !array && value !== null && typeof value === "object" ? Object.keys(value) : undefined;
        const count = array ? value.length : (names?.length ?? 0);
        const row: Row = {
            ...info,
            id: info.path,
            kind: "node",
            depth,
            count,
            isLeaf: !count,
            index: 0,
        };
        if (!count || (!needle && !expanded.has(row.id))) return row;

        if (names && (sort || props.sortKeys === true)) names.sort(sort);
        if (array && count > size) {
            populate(row, Math.ceil(count / size), (i) => {
                const start = i * size;
                const end = Math.min(start + size, count);
                const group: Row = {
                    ...info,
                    id: groupId(info.path, start),
                    kind: "group",
                    depth: depth + 1,
                    count: end - start,
                    label: `[${start} - ${end - 1}]`,
                    isLeaf: false,
                    index: 0,
                };
                if (needle || expanded.has(group.id)) {
                    populate(group, group.count, (j) => child(group, start + j));
                }
                return group;
            });
        } else {
            populate(row, count, (i) => child(row, names ? names[i] : i));
        }
        return row;
    }

    function child(parent: Row, key: string | number) {
        const container = parent.value;
        const nextValue: Value = Array.isArray(container)
            ? container[key as number]
            : container !== null && typeof container === "object"
              ? container[String(key)]
              : null;
        return node(
            {
                key,
                path: parent.path + pointer([key]),
                pathSegments: [...parent.pathSegments, key],
                value: nextValue,
            },
            parent.depth + 1
        );
    }

    function populate(parent: Row, total: number, at: (i: number) => Row) {
        const moreKey = "more:" + parent.id;
        const extra = Math.max(0, Math.floor(pages[moreKey] || 0));
        let visible = Math.min(total, needle ? pageSize : pageSize * (1 + extra));
        const children: Row[] = [];
        // Search all pages, extending the visible prefix through the last hit.
        for (let i = 0; i < (needle ? total : visible); i++) {
            const row = at(i);
            if (needle && (auto.has(row.id) || matches(row))) {
                auto.add(parent.id);
                visible = Math.max(visible, i + 1);
            } else if (filtering) {
                continue;
            }
            children.push(row);
        }
        // During search, load additional pages after the last match, not from row zero.
        if (needle && extra) visible = Math.min(total, visible + pageSize * extra);
        if (filtering && !children.length) {
            parent.isLeaf = true;
            return;
        }
        if (!auto.has(parent.id) && !expanded.has(parent.id)) return;
        if (!filtering && visible < total) {
            children.length = visible;
            children.push({
                path: parent.path,
                pathSegments: parent.pathSegments,
                key: parent.key,
                value: parent.value,
                id: moreKey,
                moreKey,
                kind: "more",
                depth: parent.depth + 1,
                count: 0,
                remaining: total - visible,
                isLeaf: true,
                index: 0,
            });
        }
        parent.children = children;
    }

    const root = node({ path: "", pathSegments: [], key: rootName || "", value: data }, 0);
    const rows = filtering && !auto.has("") && !matches(root) ? [] : [root];
    const keys: string[] = [];
    const autoKeys: string[] = [];
    let index = 0;
    function numberRows(row: Row) {
        row.index = ++index;
        if (!row.isLeaf) keys.push(row.id);
        if (auto.has(row.id)) autoKeys.push(row.id);
        row.children?.forEach(numberRows);
    }
    rows.forEach(numberRows);
    return { rows, keys, autoKeys };
}
