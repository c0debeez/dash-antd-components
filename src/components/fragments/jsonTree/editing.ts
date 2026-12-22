import type { Path, Value } from "../json/model";

export type Change = {
    action: "edit" | "rename" | "add" | "remove" | "reorder";
    pathSegments: Path;
    value?: Value;
    newKey?: string;
    index?: number;
};

function isContainer(value: unknown): value is Value[] | Record<string, Value> {
    if (value === null || typeof value !== "object") return false;
    const prototype = Object.getPrototypeOf(value);
    return Array.isArray(value) || prototype === Object.prototype || prototype === null;
}

function assertJson(value: unknown, ancestors = new Set<object>()): asserts value is Value {
    if (value === null || typeof value === "string" || typeof value === "boolean" || Number.isFinite(value)) return;
    if (!isContainer(value) || ancestors.has(value)) throw new Error("Invalid JSON value");
    ancestors.add(value);
    for (const child of Array.isArray(value) ? value : Object.values(value)) assertJson(child, ancestors);
    ancestors.delete(value);
}

function checkKey(parent: object, key: unknown): asserts key is string {
    if (typeof key !== "string") throw new Error("Missing object key");
    if (Object.prototype.hasOwnProperty.call(parent, key)) throw new Error("Key already exists");
}

export function applyChange(data: Value, change: Change): Value {
    const { action, pathSegments, value, newKey, index } = change;
    if (action === "edit" || action === "add") assertJson(value);

    function update(node: Value, depth: number): Value {
        if (depth === pathSegments.length) {
            if (action === "edit") {
                assertJson(value);
                return value;
            }
            if (action !== "add" || !isContainer(node)) throw new Error("Invalid operation at this path");
            assertJson(value);
            if (Array.isArray(node)) return [...node, value];
            checkKey(node, newKey);
            return { ...node, [newKey]: value };
        }

        const key = pathSegments[depth];
        const array = Array.isArray(node);
        if (
            !isContainer(node) ||
            (array ? !Number.isInteger(key) : typeof key !== "string") ||
            !Object.prototype.hasOwnProperty.call(node, key)
        ) {
            throw new Error("Invalid path");
        }

        if (depth === pathSegments.length - 1) {
            if (action === "rename") {
                if (array) throw new Error("Cannot rename an array item");
                if (key === newKey) return node;
                checkKey(node, newKey);
                return Object.fromEntries(Object.entries(node).map(([k, v]) => [k === key ? newKey : k, v]));
            }
            if (action === "reorder") {
                if (
                    !array ||
                    typeof index !== "number" ||
                    !Number.isInteger(index) ||
                    index < 0 ||
                    index >= node.length
                ) {
                    throw new Error("Invalid array destination");
                }
                const items = node.slice();
                items.splice(key as number, 1);
                items.splice(index, 0, node[key as number]);
                return items;
            }
            if (action === "remove") {
                const copy = array ? node.slice() : { ...node };
                if (Array.isArray(copy)) copy.splice(key as number, 1);
                else delete copy[key as string];
                return copy;
            }
        }

        const currentChild = Array.isArray(node) ? node[key as number] : node[key as string];
        const child = update(currentChild, depth + 1);
        if (!Array.isArray(node)) return { ...node, [key]: child };
        const items = node.slice();
        items[key as number] = child;
        return items;
    }

    return update(data, 0);
}
