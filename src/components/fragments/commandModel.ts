import type { CommandItem } from "props/utilities/Command";

export interface CommandEntry {
    item: CommandItem;
    path: Array<string | number>;
    disabled: boolean;
    children?: CommandEntry[];
}

export function filterCommands(
    items: CommandItem[],
    matches: (item: CommandItem) => boolean,
    path: Array<string | number> = [],
    disabled = false,
    seen = new Set<string>()
): CommandEntry[] {
    return items.flatMap((item, index) => {
        if (!item || typeof item.key !== "string") return [];
        const entry = { item, path: [...path, index], disabled: disabled || Boolean(item.disabled) };
        if (item.children || item.type === "group") {
            const children = filterCommands(
                item.children ?? [],
                matches,
                [...entry.path, "children"],
                entry.disabled,
                seen
            );
            return children.length ? [{ ...entry, children }] : [];
        }
        if (seen.has(item.key) || !matches(item)) return [];
        seen.add(item.key);
        return [entry];
    });
}

export function matchesCommand(query: string, item: CommandItem): boolean {
    const terms = query.trim().toLocaleLowerCase().split(/\s+/);
    const fields = [item.key, item.label, item.extra, ...(item.keywords ?? [])]
        .filter((field): field is string | number => typeof field === "string" || typeof field === "number")
        .join(" ")
        .toLocaleLowerCase();
    return terms.every((term) => fields.includes(term));
}

export function enabledCommands(entries: CommandEntry[]): CommandEntry[] {
    return entries.flatMap((entry) =>
        entry.children ? enabledCommands(entry.children) : entry.disabled ? [] : [entry]
    );
}

export function nextCommand(entries: CommandEntry[], activeKey: string | null | undefined, direction: 1 | -1) {
    if (!entries.length) return undefined;
    const index = entries.findIndex(({ item }) => item.key === activeKey);
    if (index === -1) return direction === 1 ? entries[0] : entries[entries.length - 1];
    return entries[(index + direction + entries.length) % entries.length];
}
