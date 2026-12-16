import DOMPurify from "dompurify";
import type { Editor, JSONContent } from "@tiptap/core";
import type { Props } from "./context";

export function safeUrl(input: string, image = false, allowBase64 = false) {
    if (!input || typeof input !== "string") return false;
    if (image && allowBase64 && /^data:image\/(png|jpeg|webp|gif);base64,[a-z0-9+/=]+$/i.test(input)) return true;
    try {
        const { protocol } = new URL(input, document.baseURI);
        return ["https:", "http:"].includes(protocol) || (!image && ["mailto:", "tel:"].includes(protocol));
    } catch {
        return false;
    }
}
const safeStyle = (value: string) => !/[\\{};@]|url\s*\(|expression\s*\(/i.test(value);
export function cleanHTML(html: string, allow = false) {
    const body = DOMPurify.sanitize(html, {
        RETURN_DOM: true,
        USE_PROFILES: { html: true },
        FORBID_TAGS: ["style", "form", "video", "audio", "object", "iframe", "embed", "source"],
    });
    if (!(body instanceof HTMLElement)) return "";
    body.querySelectorAll("img").forEach((img) => {
        if (!safeUrl(img.getAttribute("src") || "", true, allow)) img.remove();
    });
    body.querySelectorAll("a[href]").forEach((a) => {
        if (!safeUrl(a.getAttribute("href") || "")) a.removeAttribute("href");
    });
    body.querySelectorAll<HTMLElement>("[style]").forEach((el) => {
        const styles = el.style;
        for (const key of Array.from(styles)) {
            if (
                !["color", "background-color", "font-family", "font-size", "line-height", "text-align"].includes(key) ||
                !safeStyle(styles.getPropertyValue(key))
            )
                styles.removeProperty(key);
        }
    });
    return body.innerHTML;
}
function cleanNode(node: JSONContent, allow: boolean): JSONContent {
    if (!node || typeof node.type !== "string") throw new Error("Invalid document");
    const attrs = { ...node.attrs };
    if (node.type === "image" && !safeUrl(attrs.src, true, allow)) throw new Error("Invalid image URL");
    if (node.type === "link" && !safeUrl(attrs.href)) throw new Error("Invalid link");
    for (const [key, val] of Object.entries(attrs)) {
        if (typeof val === "string" && !["src", "href", "title", "alt"].includes(key) && !safeStyle(val))
            delete attrs[key];
    }
    return {
        ...node,
        attrs,
        content: node.content?.map((c) => cleanNode(c, allow)),
        marks: node.marks?.map((m) => ({ ...cleanNode(m, allow), type: m.type })),
    };
}
export function input(editor: Editor, raw: Props["value"], p: Props) {
    const allow = !!p.image?.allowBase64;
    if (!raw) return "";
    if (typeof raw === "string" && p.format !== "markdown") return cleanHTML(raw, allow);
    const doc = typeof raw === "string" ? editor.markdown!.parse(raw) : raw;
    const node = editor.schema.nodeFromJSON(cleanNode(doc, allow));
    if (node.type !== editor.schema.topNodeType) throw new Error("Expected a document");
    node.check();
    return node.toJSON();
}
export function output(editor: Editor, format: Props["format"]) {
    if (editor.isEmpty) return format === "json" ? null : "";
    if (format === "json") return editor.getJSON();
    return format === "markdown" ? editor.getMarkdown() : editor.getHTML();
}
export function stats(editor: Editor) {
    return {
        isEmpty: editor.isEmpty,
        characterCount: editor.storage.characterCount.characters(),
        wordCount: editor.storage.characterCount.words(),
    };
}
