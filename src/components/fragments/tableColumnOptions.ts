type Column = Record<string, unknown>;

type LocalSorter = {
    type: "string" | "number" | "date";
    locale?: string;
    numeric?: boolean;
    sensitivity?: Intl.CollatorOptions["sensitivity"];
    nulls?: "first" | "last";
    multiple?: number;
};

const readField = (record: Column, dataIndex: unknown): unknown => {
    const path = Array.isArray(dataIndex) ? dataIndex : [dataIndex];
    return path.reduce<unknown>((value, key) => {
        if (!value || typeof value !== "object" || (typeof key !== "string" && typeof key !== "number"))
            return undefined;
        return Object.prototype.hasOwnProperty.call(value, key) ? (value as Column)[key] : undefined;
    }, record);
};

export const resolveLocalSorter = (sorter: unknown, dataIndex: unknown): unknown => {
    if (!sorter || typeof sorter !== "object") return sorter;
    const { type, locale, numeric, sensitivity, nulls, multiple } = sorter as LocalSorter;
    if (type !== "string" && type !== "number" && type !== "date") return sorter;

    let collator: Intl.Collator | undefined;
    if (type === "string") {
        try {
            collator = new Intl.Collator(locale, { numeric, sensitivity });
        } catch {
            collator = new Intl.Collator();
        }
    }
    const normalize = (value: unknown): string | number | undefined => {
        if (type === "string")
            return typeof value === "string" || typeof value === "number" ? String(value) : undefined;
        if (typeof value !== "number" && (typeof value !== "string" || !value.trim())) return undefined;
        const number = type === "date" && typeof value === "string" ? Date.parse(value) : Number(value);
        return Number.isFinite(number) ? number : undefined;
    };
    return {
        ...(typeof multiple === "number" ? { multiple } : {}),
        compare(left: Column, right: Column, order?: "ascend" | "descend") {
            const a = normalize(readField(left, dataIndex));
            const b = normalize(readField(right, dataIndex));
            if (a === undefined || b === undefined) {
                if (a === b) return 0;
                // Ant Design reverses the result for descending sorts.
                return (a === undefined ? 1 : -1) * (nulls === "first" ? -1 : 1) * (order === "descend" ? -1 : 1);
            }
            return collator ? collator.compare(String(a), String(b)) : Number(a) - Number(b);
        },
    };
};

export const isTableColumnHidden = (column: Column, visible: ReadonlySet<unknown>): boolean => {
    if (column.hidden === true) return true;
    if (column.type === "expand" || column.type === "selection") return false;
    if (Array.isArray(column.children) && column.children.length > 0) {
        return column.children.every((child: unknown) => {
            return !child || typeof child !== "object" || isTableColumnHidden(child as Column, visible);
        });
    }
    // As with Ant Design sorter keys, a leaf's dataIndex is the fallback for its key.
    const key = column.key ?? (Array.isArray(column.dataIndex) ? column.dataIndex.join(".") : column.dataIndex);
    return !visible.has(key);
};
