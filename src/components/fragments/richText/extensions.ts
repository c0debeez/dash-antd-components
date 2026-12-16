import { Extension } from "@tiptap/core";
import StarterKit from "@tiptap/starter-kit";
import { CharacterCount } from "@tiptap/extensions";
import { TextStyleKit } from "@tiptap/extension-text-style";
import TextAlign from "@tiptap/extension-text-align";
import Highlight from "@tiptap/extension-highlight";
import Image from "@tiptap/extension-image";
import { TableKit } from "@tiptap/extension-table";
import { TaskItem, TaskList } from "@tiptap/extension-list";
import { Details, DetailsContent, DetailsSummary } from "@tiptap/extension-details";
import Subscript from "@tiptap/extension-subscript";
import Superscript from "@tiptap/extension-superscript";
import Mention from "@tiptap/extension-mention";
import { Plugin } from "@tiptap/pm/state";
import { Decoration, DecorationSet } from "@tiptap/pm/view";
import type { Node } from "@tiptap/pm/model";
import type { Props } from "./context";

export function extensions(p: Props, getProps: () => Props) {
    return [
        StarterKit.configure({ link: { openOnClick: false, defaultProtocol: "https" }, trailingNode: false }),
        CharacterCount.configure({ limit: p.maxLength }),
        TextStyleKit,
        TextAlign.configure({ types: ["heading", "paragraph"] }),
        Highlight.configure({ multicolor: true }),
        Image.configure({ allowBase64: !!p.image?.allowBase64 }),
        TableKit,
        TaskList,
        TaskItem.configure({ nested: true }),
        Details,
        DetailsContent,
        DetailsSummary,
        Subscript,
        Superscript,
        Mention.configure({ suggestions: [], HTMLAttributes: { class: "dac-rich-mention" } }),
        decorations.configure({ getProps }),
    ];
}

// Load the existing Prism grammars only when a code block actually needs them.
const decorations = Extension.create<{ getProps: () => Props }>({
    name: "richDecorations",
    addProseMirrorPlugins() {
        let highlight: typeof import("./highlightCode").highlightCode | undefined;
        let loading = false;
        const editor = this.editor;
        const { getProps } = this.options;
        function decorate(doc: Node, spaces: boolean) {
            const marks: Decoration[] = [];
            doc.descendants((node, pos) => {
                const name = node.type.name;
                if (name === "image" || name === "table" || name === "codeBlock") {
                    // Use decorations to keep presentation out of the stored document.
                    const { styles, classNames } = getProps();
                    if (styles?.[name] || classNames?.[name]) {
                        const style = document.createElement("span").style;
                        Object.assign(style, styles?.[name]);
                        marks.push(
                            Decoration.node(pos, pos + node.nodeSize, {
                                class: classNames?.[name] ?? "",
                                style: style.cssText,
                            })
                        );
                    }
                }
                if (name === "codeBlock") {
                    if (highlight) marks.push(...highlight(node.textContent, node.attrs.language, pos + 1));
                    else if (!loading) {
                        loading = true;
                        void import(/* webpackChunkName: "async-rich-text-code" */ "./highlightCode")
                            .then((module) => {
                                highlight = module.highlightCode;
                                if (!editor.isDestroyed)
                                    editor.view.dispatch(editor.state.tr.setMeta("highlight", true));
                            })
                            .catch(() => {
                                loading = false;
                            });
                    }
                    return false;
                }
                if (spaces && node.isText)
                    for (const m of node.text!.matchAll(/ /g)) {
                        marks.push(Decoration.inline(pos + m.index!, pos + m.index! + 1, { class: "dac-rich-space" }));
                    }
            });
            return DecorationSet.create(doc, marks);
        }
        return [
            new Plugin({
                state: {
                    init: (_, s) => ({ marks: decorate(s.doc, false), spaces: false }),
                    apply(tr, old) {
                        const spaces = tr.getMeta("showSpaces") ?? old.spaces;
                        return tr.docChanged ||
                            tr.getMeta("richStyles") ||
                            tr.getMeta("highlight") ||
                            spaces !== old.spaces
                            ? { marks: decorate(tr.doc, spaces), spaces }
                            : old;
                    },
                },
                props: {
                    decorations(s) {
                        return this.getState(s)?.marks;
                    },
                },
            }),
        ];
    },
});
