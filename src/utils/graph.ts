/** Preserve native graph keys (target, parent, children) when publishing model data. */
export const serializeGraphData = <T>(value: T): T => JSON.parse(JSON.stringify(value));
