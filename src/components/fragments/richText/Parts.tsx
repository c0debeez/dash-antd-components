import React, { useContext, useState, useEffect, useRef } from "react";
import { EditorContent, useEditorState } from "@tiptap/react";
import { BubbleMenu, FloatingMenu } from "@tiptap/react/menus";
import type * as P from "props/extensions/RichTextEditor";
import { RichContext, slot, type Part, type Context } from "./context";
import { RichTextControlsGroup, actionName } from "./Controls";
import { cleanHTML, stats } from "./content";
import { execute } from "./actions";

export function RichTextContent(p: Part<P.RichTextContentProps>) {
    const c = useContext(RichContext);
    const empty = useEditorState({ editor: c?.editor ?? null, selector: ({ editor }) => editor?.isEmpty });
    if (!c) return null;
    const { props: settings, editor } = c;
    return (
        <div
            {...slot(settings, "content", p, {
                height: settings.height,
                maxHeight: settings.maxHeight,
                overflowY: "auto",
            })}
        >
            {c.source && (
                <textarea
                    className="dac-rich-source"
                    aria-label="HTML"
                    defaultValue={editor.getHTML()}
                    readOnly={c.locked}
                    style={{ minHeight: settings.minHeight ?? 160 }}
                    onBlur={(ev) => {
                        if (!c.locked)
                            editor.commands.setContent(cleanHTML(ev.target.value, settings.image?.allowBase64));
                    }}
                />
            )}
            {empty && !c.source && settings.placeholder && (
                <span aria-hidden {...slot(settings, "placeholder")}>
                    {settings.placeholder}
                </span>
            )}
            <EditorContent
                editor={editor}
                {...slot(
                    settings,
                    "editor",
                    {},
                    {
                        minHeight: settings.minHeight ?? 160,
                        display: c.source ? "none" : undefined,
                    }
                )}
            />
            {!c.source && !c.locked && (settings.mentions || settings.slashCommand) && <Suggest ctx={c} />}
        </div>
    );
}
function Suggest({ ctx: c }: { ctx: Context }) {
    const { editor: e, props: p } = c;
    const [active, setActive] = useState(0);
    const [dismissed, dismiss] = useState("");
    const match = useEditorState({
        editor: e,
        selector: ({ editor }) => {
            const { empty, $from, from } = editor.state.selection;
            if (!empty || !$from.parent.isTextblock || editor.isActive("codeBlock")) return null;
            const text = $from.parent.textBetween(0, $from.parentOffset, undefined, " ");
            const m = /(?:^|\s)(@[^\s@]*)$|^(\/[^\s/]*)$/.exec(text);
            if (!m) return null;
            return { word: m[1] ?? m[2], from };
        },
    });
    const key = match ? match.from + match.word : "";
    useEffect(() => {
        setActive(0);
        dismiss("");
    }, [key]);
    const mention = match?.word.startsWith("@");
    const choices = mention
        ? p.mentions
        : p.slashCommand === true
          ? ["paragraph", "bulletList", "orderedList", "taskList", "blockquote", "codeBlock", "table"]
          : p.slashCommand || [];
    const items = (choices ?? [])
        .filter((s) => s.toLowerCase().includes(match?.word.slice(1).toLowerCase() ?? ""))
        .slice(0, 8);
    const visible = !!match && !!items.length && key !== dismissed;
    const list = useRef<HTMLDivElement>(null);
    function choose(i: number) {
        if (!match || !items[i]) return;
        const chain = e
            .chain()
            .focus()
            .deleteRange({ from: match.from - match.word.length, to: match.from });
        if (mention)
            chain
                .insertContent([
                    { type: "mention", attrs: { id: items[i], label: items[i] } },
                    { type: "text", text: " " },
                ])
                .run();
        else {
            chain.run();
            execute(c, { action: items[i], commandId: 0 });
        }
    }
    useEffect(() => {
        if (!visible || !match || !list.current) return;
        const box = e.view.coordsAtPos(match.from);
        const root = c.popup().getBoundingClientRect();
        list.current.style.left = Math.max(0, Math.min(box.left - root.left, root.width - 170)) + "px";
        list.current.style.top = box.bottom - root.top + c.popup().scrollTop + "px";
        const handle = (ev: KeyboardEvent) => {
            if (ev.isComposing || !["ArrowDown", "ArrowUp", "Enter", "Escape"].includes(ev.key)) return;
            ev.preventDefault();
            ev.stopPropagation();
            if (ev.key === "Escape") dismiss(key);
            else if (ev.key === "Enter") choose(active);
            else setActive((active + (ev.key === "ArrowUp" ? -1 : 1) + items.length) % items.length);
        };
        const dom = e.view.dom;
        dom.addEventListener("keydown", handle, true);
        return () => dom.removeEventListener("keydown", handle, true);
    });
    if (!visible) return null;
    return (
        <div ref={list} className="dac-rich-suggest" role="listbox">
            {items.map((s, i) => (
                <button
                    type="button"
                    role="option"
                    aria-selected={active === i}
                    key={s}
                    onMouseDown={(ev) => ev.preventDefault()}
                    onClick={() => choose(i)}
                >
                    {mention ? s : actionName(c, s)}
                </button>
            ))}
        </div>
    );
}

export function RichTextFooter(p: Part<P.RichTextFooterProps>) {
    const c = useContext(RichContext);
    const count = useEditorState({ editor: c?.editor ?? null, selector: ({ editor }) => editor && stats(editor) });
    if (!c || !count) return null;
    return (
        <div {...slot(c.props, "footer", p)}>
            {p.children}
            {p.showCount !== false && (
                <span {...slot(c.props, "counter")}>
                    {count.characterCount}
                    {c.props.maxLength != null ? " / " + c.props.maxLength : ""}
                    {p.showWords ? " · " + count.wordCount + " " + c.label("words", "words", "词") : ""}
                </span>
            )}
        </div>
    );
}
export function RichTextBubbleMenu(p: Part<P.RichTextBubbleMenuProps>) {
    const c = useContext(RichContext);
    if (!c || c.locked || c.source) return null;
    return (
        <BubbleMenu editor={c.editor} appendTo={c.popup} {...slot(c.props, "bubbleMenu", p)}>
            {p.children ?? <RichTextControlsGroup items={p.items ?? ["bold", "italic", "underline", "link"]} />}
        </BubbleMenu>
    );
}
export function RichTextFloatingMenu(p: Part<P.RichTextFloatingMenuProps>) {
    const c = useContext(RichContext);
    if (!c || c.locked || c.source) return null;
    return (
        <FloatingMenu editor={c.editor} appendTo={c.popup} {...slot(c.props, "floatingMenu", p)}>
            {p.children ?? <RichTextControlsGroup items={p.items ?? ["heading", "bulletList", "image"]} />}
        </FloatingMenu>
    );
}
