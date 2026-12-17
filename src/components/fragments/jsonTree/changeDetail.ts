import type { Change } from "./editing";
import { pointer, type Info } from "../json/model";

export function changeDetail({ path, pathSegments, key, value }: Info, change: Change) {
    if (change.action === "add") {
        const newKey = Array.isArray(value) ? value.length : change.newKey!;
        const segments = [...pathSegments, newKey];
        return { path: pointer(segments), pathSegments: segments, key: newKey, value: change.value };
    }
    const detail = { path, pathSegments, key, oldValue: value };
    if (change.action === "rename") return { ...detail, oldKey: key, newKey: change.newKey };
    if (change.action === "reorder") return { ...detail, fromIndex: key, toIndex: change.index };
    if (change.action === "edit") return { ...detail, value: change.value };
    return detail;
}
