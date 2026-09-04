/** Return an enumerable shallow copy without the selected properties. */
export const omit = <T extends object, K extends PropertyKey>(
    keys: readonly K[],
    source: T
): Omit<T, Extract<keyof T, K>> => {
    const excluded = new Set<PropertyKey>(keys);
    return Object.fromEntries(Object.entries(source).filter(([key]) => !excluded.has(key))) as Omit<
        T,
        Extract<keyof T, K>
    >;
};

/** Read a nested property without invoking accessors on missing parents. */
export const getPath = (segments: readonly (string | number)[], source: unknown): unknown => {
    let current = source;
    for (const segment of segments) {
        if ((typeof current !== "object" && typeof current !== "function") || current === null) return undefined;
        current = (current as Record<string | number, unknown>)[segment];
    }
    return current;
};
