import { buildTree, type Row, type TreeOptions, type Value } from "../json/model";

export type ViewerRow = Omit<Row, "children" | "kind"> & {
    kind: Row["kind"] | "close";
    open: boolean;
    comma: boolean;
    showKey: boolean;
    canToggle: boolean;
    parentId?: string;
};

type ViewerOptions = {
    expanded: ReadonlySet<string>;
    pages: Record<string, number>;
    sort?: (a: string, b: string) => number;
    props: Omit<TreeOptions, "searchMode" | "searchTarget"> & {
        expandable?: boolean;
        allExpanded?: boolean;
    };
};

export function buildRows(data: Value, { expanded, pages, sort, props }: ViewerOptions): ViewerRow[] {
    const rootName = props.rootName ?? false;
    const { rows } = buildTree(data, {
        expanded: { has: (id) => id === "" || props.allExpanded === true || expanded.has(id) },
        pages,
        sort,
        query: "",
        props: { ...props, rootName },
    });
    const result: ViewerRow[] = [];
    const unlocked = props.expandable !== false && !props.allExpanded;

    function append({ children, ...row }: Row, comma: boolean, parentId?: string) {
        const open = !!children;
        const node = row.kind === "node";
        result.push({
            ...row,
            parentId,
            index: result.length + 1,
            open,
            comma: comma && !open && row.kind !== "more",
            showKey: node && (row.depth === 0 ? rootName !== false : typeof row.key === "string"),
            canToggle: unlocked && row.depth > 0 && !row.isLeaf,
        });
        if (!children) return;

        // A group is a range header, not a nested JSON array. Its final item
        // inherits the separator before the next range, without extra brackets.
        children.forEach((child, i) => {
            append(child, i + 1 < children.length || (!node && comma), row.id);
        });
        if (node) {
            result.push({
                ...row,
                id: "close:" + row.id,
                kind: "close",
                parentId: row.id,
                index: result.length + 1,
                isLeaf: true,
                open: false,
                comma,
                showKey: false,
                canToggle: false,
            });
        }
    }

    append(rows[0], false);
    return result;
}
