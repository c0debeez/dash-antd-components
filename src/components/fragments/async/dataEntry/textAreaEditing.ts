import type { TextAreaInputProps } from "props/shared/compound";

export function matchesSubmit(mode: TextAreaInputProps["submitOn"], event: React.KeyboardEvent): boolean {
    if (mode === "none" || event.key !== "Enter") return false;
    if (mode === undefined) return true;
    if (event.altKey || event.shiftKey) return false;
    if (mode === "enter") return !event.ctrlKey && !event.metaKey;
    if (mode === "mod+enter" && /Mac|iPhone|iPad|iPod/.test(navigator.platform)) {
        return event.metaKey === true && !event.ctrlKey;
    }
    return event.ctrlKey === true && !event.metaKey;
}

export function clampSelection(start: number, end: number, length: number) {
    if (!Number.isFinite(start) || !Number.isFinite(end)) return;
    const clamp = (offset: number) => Math.min(length, Math.max(0, Math.trunc(offset)));
    return { start: clamp(Math.min(start, end)), end: clamp(Math.max(start, end)) };
}

export function getInsertion(
    input: Pick<HTMLTextAreaElement, "value" | "selectionStart" | "selectionEnd" | "maxLength">,
    request: { text: string; position?: "selection" | "start" | "end" }
) {
    const { value, selectionStart, selectionEnd, maxLength } = input;
    const range =
        request.position === "start"
            ? { start: 0, end: 0 }
            : request.position === "end"
              ? { start: value.length, end: value.length }
              : { start: selectionStart, end: selectionEnd };
    const text = request.text.replace(/\r\n?/g, "\n");
    const available = maxLength < 0 ? text.length : Math.max(0, maxLength - value.length + range.end - range.start);
    let replacement = text.slice(0, available);
    // Do not split a surrogate pair at the maxlength boundary.
    if (available < text.length && /[\uD800-\uDBFF]$/.test(replacement)) replacement = replacement.slice(0, -1);
    return { range, replacement };
}
