import type { Editor } from "@tiptap/core";
import { input, safeUrl } from "./content";
import type { Context, Props } from "./context";

const actions = {
    bold: (e: Editor) => e.commands.toggleBold(),
    italic: (e: Editor) => e.commands.toggleItalic(),
    underline: (e: Editor) => e.commands.toggleUnderline(),
    strike: (e: Editor) => e.commands.toggleStrike(),
    code: (e: Editor) => e.commands.toggleCode(),
    superscript: (e: Editor) => e.commands.toggleSuperscript(),
    subscript: (e: Editor) => e.commands.toggleSubscript(),
    clearFormatting: (e: Editor) => e.chain().unsetAllMarks().clearNodes().run(),
    paragraph: (e: Editor) => e.commands.setParagraph(),
    blockquote: (e: Editor) => e.commands.toggleBlockquote(),
    horizontalRule: (e: Editor) => e.commands.setHorizontalRule(),
    bulletList: (e: Editor) => e.commands.toggleBulletList(),
    orderedList: (e: Editor) => e.commands.toggleOrderedList(),
    taskList: (e: Editor) => e.commands.toggleTaskList(),
    undo: (e: Editor) => e.commands.undo(),
    redo: (e: Editor) => e.commands.redo(),
    unlink: (e: Editor) => e.chain().extendMarkRange("link").unsetLink().run(),
    table: (e: Editor) => e.commands.insertTable({ rows: 3, cols: 3, withHeaderRow: true }),
    addRow: (e: Editor) => e.commands.addRowAfter(),
    addColumn: (e: Editor) => e.commands.addColumnAfter(),
    deleteRow: (e: Editor) => e.commands.deleteRow(),
    deleteColumn: (e: Editor) => e.commands.deleteColumn(),
    deleteTable: (e: Editor) => e.commands.deleteTable(),
    codeBlock: (e: Editor) => e.commands.toggleCodeBlock(),
    details: (e: Editor) => (e.isActive("details") ? e.commands.unsetDetails() : e.commands.setDetails()),
    hardBreak: (e: Editor) => e.commands.setHardBreak(),
    selectAll: (e: Editor) => e.commands.selectAll(),
    clear: (e: Editor) => e.commands.clearContent(),
};
export function execute(ctx: Context, cmd: NonNullable<Props["command"]>) {
    const { editor: e, props: p } = ctx;
    const name = cmd.action.replace(/^toggle([A-Z])/, (_, c: string) => c.toLowerCase());
    if (p.disabled) return;
    if (name === "fullscreen") return ctx.toggleFullscreen();
    if (name === "focus") return e.commands.focus();
    if (name === "blur") return e.commands.blur();
    if (ctx.locked) return;
    if (name === "source") return ctx.toggleSource();
    if (ctx.source) return;
    if (name === "setSelection")
        return e.commands.setTextSelection({ from: cmd.from ?? 1, to: cmd.to ?? cmd.from ?? 1 });
    if (name === "insertText") return e.commands.insertContent({ type: "text", text: cmd.text ?? "" });
    if (name === "insertContent") return e.commands.insertContent(input(e, cmd.content, p));
    if (name === "insertImage" && cmd.src && safeUrl(cmd.src, true, p.image?.allowBase64))
        return e.commands.setImage({ src: cmd.src });
    if (name === "setLink" && cmd.href && safeUrl(cmd.href))
        return e.chain().extendMarkRange("link").setLink({ href: cmd.href }).run();
    const align = /^align(Left|Right|Center|Justify)$/.exec(name);
    if (align) return e.commands.setTextAlign(align[1].toLowerCase());
    if (Object.prototype.hasOwnProperty.call(actions, name)) return actions[name as keyof typeof actions](e);
    ctx.error("Invalid editor action or URL");
}
