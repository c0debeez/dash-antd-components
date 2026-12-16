import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import { ConfigProvider, Form, theme, Alert } from "antd";
import { useEditor } from "@tiptap/react";
import type { Editor, Extension } from "@tiptap/core";
import { getLoadingState } from "utils/dash3";
import { matchesSubmit } from "../async/dataEntry/textAreaEditing";
import { RichContext, slot, type Context, type Props } from "./context";
import { extensions } from "./extensions";
import { cleanHTML, input, output, safeUrl, stats } from "./content";
import { execute } from "./actions";
import { RichTextToolbar } from "./Controls";
import { RichTextContent, RichTextBubbleMenu, RichTextFloatingMenu, RichTextFooter } from "./Parts";
import "./editor.css";

export function Runtime(p: Props & { markdown?: Extension }) {
    const { token: t } = theme.useToken();
    const config = ConfigProvider.useConfig();
    const { locale, input: inputConfig } = React.useContext(ConfigProvider.ConfigContext);
    const form = Form.Item.useStatus();
    const disabled = p.disabled ?? config.componentDisabled ?? false;
    const locked = disabled || !!p.readOnly;
    const size = p.size ?? config.componentSize ?? "middle";
    const status = p.status ?? form.status;
    const root = useRef<HTMLDivElement>(null);
    const latest = useRef(p);
    latest.current = p;
    const [fullscreen, expand] = useState(false);
    const [source, toggle] = useState(false);
    const ariaLabel = String(p["aria-label" as keyof Props] ?? p.placeholder ?? "Rich text");
    const [problem, warn] = useState("");
    const loading = getLoadingState(p.loading_state);
    const pending = useRef(false);
    const timer = useRef<number>();
    const uploads = useRef(new Set<AbortController>());
    const lastCommand = useRef<string | number>();
    const composing = useRef(false);
    const draft = useRef<unknown>();
    const active = useRef(false);
    const zh = (p.lang ?? locale?.locale ?? "en").startsWith("zh");
    const label: Context["label"] = (key, en, cn) => p.labels?.[key] ?? (zh ? cn : en);

    function event(name: string, detail: Record<string, unknown> = {}) {
        return latest.current.events?.includes(name) ? { eventData: { name, detail, timestamp: Date.now() } } : {};
    }
    function error(message: string) {
        warn(message);
        const data = event("error", { message });
        if (data.eventData) latest.current.setProps?.(data);
    }
    function flush(e: Editor, extra: Record<string, unknown> = {}) {
        window.clearTimeout(timer.current);
        if (e.isDestroyed) return;
        const settings = latest.current;
        if (pending.current) {
            pending.current = false;
            settings.setProps?.({
                value: draft.current,
                ...(settings.trackStats ? stats(e) : {}),
                ...event("update"),
                ...extra,
            });
        } else if (Object.keys(extra).length) settings.setProps?.(extra);
    }
    function changed(e: Editor) {
        if (composing.current || e.isDestroyed) return;
        const settings = latest.current;
        draft.current = output(e, settings.format);
        pending.current = true;
        settings.onChange?.(draft.current);
        window.clearTimeout(timer.current);
        if (settings.debounce === true) return;
        if (typeof settings.debounce === "number" && settings.debounce > 0)
            timer.current = window.setTimeout(() => flush(e), settings.debounce);
        else flush(e);
    }
    const editor = useEditor(
        {
            immediatelyRender: false,
            shouldRerenderOnTransaction: false,
            extensions: [...extensions(p, () => latest.current), ...(p.markdown ? [p.markdown] : [])],
            editable: !locked,
            autofocus: p.autoFocus && !locked ? "end" : false,
            editorProps: {
                attributes: { role: "textbox", "aria-multiline": "true" },
                transformPastedHTML: (html) => cleanHTML(html, latest.current.image?.allowBase64),
                handlePaste: (_, ev) => files(ev.clipboardData?.files),
                handleDrop: (_, ev) => files(ev.dataTransfer?.files),
                handleDOMEvents: {
                    compositionstart: () => {
                        composing.current = true;
                        return false;
                    },
                    compositionend: () => {
                        composing.current = false;
                        queueMicrotask(() => {
                            if (editor && !editor.isDestroyed) changed(editor);
                        });
                        return false;
                    },
                },
            },
            onUpdate: ({ editor: e }) => changed(e),
            onSelectionUpdate: ({ editor: e }) => {
                if (!latest.current.trackSelection || composing.current) return;
                const { from, to, empty } = e.state.selection;
                latest.current.setProps?.({
                    selection: { from, to, empty, text: e.state.doc.textBetween(from, to, " ") },
                });
            },
        },
        [p.maxLength, p.image?.allowBase64]
    );
    useLayoutEffect(() => {
        if (editor) editor.view.dispatch(editor.state.tr.setMeta("richStyles", true));
    }, [editor, p.styles, p.classNames]);
    const incoming = p.value === undefined && !p.onChange ? p.defaultValue : p.value;
    const initialized = useRef<Editor>();
    useLayoutEffect(() => {
        if (!editor) return;
        if (initialized.current !== editor) {
            initialized.current = editor;
            draft.current = undefined;
        }
        if (incoming === draft.current && incoming !== undefined) return;
        if (typeof incoming === "object" && incoming && JSON.stringify(incoming) === JSON.stringify(draft.current))
            return;
        window.clearTimeout(timer.current);
        pending.current = false;
        try {
            const content = input(editor, incoming, p);
            if (
                !editor
                    .chain()
                    .setMeta("addToHistory", false)
                    .setContent(content, { emitUpdate: false, errorOnInvalidContent: true })
                    .run()
            )
                throw new Error();
            draft.current = incoming;
            warn("");
        } catch {
            error("Invalid document");
        }
        // External changes only; a Dash echo must not replace the live selection or undo history.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [editor, incoming, p.format]);
    useEffect(() => {
        if (!editor) return;
        editor.setEditable(!locked && !source, false);
        editor.view.dom.setAttribute("aria-readonly", String(locked));
        editor.view.dom.setAttribute("aria-disabled", String(disabled));
        editor.view.dom.setAttribute("aria-label", ariaLabel);
    }, [editor, locked, source, disabled, ariaLabel]);
    useEffect(() => {
        const requests = uploads.current;
        return () => {
            window.clearTimeout(timer.current);
            requests.forEach((c) => c.abort());
            requests.clear();
        };
    }, [editor]);

    function files(list?: FileList) {
        if (!list?.length || locked) return false;
        Array.from(list).forEach(upload);
        return true;
    }
    async function upload(file: File) {
        if (!editor || locked) return;
        const settings = p.image;
        const accept = settings?.accept ?? ["image/png", "image/jpeg", "image/webp", "image/gif"];
        if (!accept.includes(file.type) || file.size > (settings?.maxSize ?? 5242880))
            return error("Invalid image type or size");
        if (!settings?.uploadUrl && !settings?.allowBase64) return error("Image upload is not configured");
        const controller = new AbortController();
        const requests = uploads.current;
        requests.add(controller);
        let pos = editor.state.selection.from;
        const map = ({ transaction }: import("@tiptap/core").EditorEvents["transaction"]) => {
            pos = transaction.mapping.map(pos);
        };
        editor.on("transaction", map);
        try {
            let src: string;
            if (settings?.uploadUrl) {
                const body = new FormData();
                body.append(settings.name ?? "file", file);
                const res = await fetch(settings.uploadUrl, { method: "POST", body, signal: controller.signal });
                if (!res.ok) throw new Error();
                src = (await res.json()).url;
            } else {
                src = await new Promise<string>((resolve, reject) => {
                    const reader = new FileReader();
                    reader.onload = () => resolve(String(reader.result));
                    reader.onerror = reject;
                    reader.readAsDataURL(file);
                });
            }
            if (editor.isDestroyed || !editor.isEditable || controller.signal.aborted) return;
            if (!safeUrl(src, true, settings?.allowBase64)) throw new Error();
            editor.commands.insertContentAt(pos, { type: "image", attrs: { src, alt: file.name } });
            const data = event("upload", { name: file.name });
            if (data.eventData) latest.current.setProps?.(data);
        } catch {
            if (!controller.signal.aborted) error("Image upload failed");
        } finally {
            editor.off("transaction", map);
            requests.delete(controller);
        }
    }
    const ctx: Context | null = editor
        ? {
              editor,
              props: { ...p, size: size === "medium" ? "middle" : size, disabled },
              locked,
              source,
              toggleSource: () => toggle((v) => !v),
              fullscreen,
              toggleFullscreen: () => expand((v) => !v),
              label,
              error,
              popup: () => root.current ?? document.body,
              upload,
          }
        : null;
    useEffect(() => {
        if (!ctx || !p.command || lastCommand.current === p.command.commandId) return;
        lastCommand.current = p.command.commandId;
        try {
            execute(ctx, p.command);
        } catch {
            error("Invalid editor command");
        }
    });
    if (!ctx || !editor) return null;
    const variant = p.variant ?? inputConfig?.variant ?? "outlined";
    const accent = status === "error" ? t.colorError : status === "warning" ? t.colorWarning : t.colorPrimary;
    const base = {
        "--rt-border": status === "error" || status === "warning" ? accent : t.colorBorder,
        "--rt-accent": accent,
        "--rt-fill": t.colorFillAlter,
        "--rt-muted": t.colorTextSecondary,
        "--rt-bg": t.colorBgContainer,
        "--rt-elevated": t.colorBgElevated,
        "--rt-hover": t.colorPrimaryBg,
        "--rt-split": t.colorBorderSecondary,
        "--rt-string": t.colorSuccess,
        "--rt-code": t.fontFamilyCode,
        "--rt-placeholder": t.colorTextPlaceholder,
        "--rt-ring": t.controlOutline,
        "--rt-radius": t.borderRadius + "px",
        "--rt-shadow": t.boxShadowSecondary,
        color: disabled ? t.colorTextDisabled : t.colorText,
        fontFamily: t.fontFamily,
        lineHeight: t.lineHeight,
        fontSize: size === "small" ? t.fontSizeSM : size === "large" ? t.fontSizeLG : t.fontSize,
        background: disabled
            ? t.colorBgContainerDisabled
            : variant === "filled"
              ? t.colorFillTertiary
              : t.colorBgContainer,
    };
    return (
        <RichContext.Provider value={ctx}>
            <div
                {...slot(p, "root", p, base)}
                ref={root}
                data-dash-is-loading={loading || undefined}
                data-variant={variant}
                data-fullscreen={fullscreen || undefined}
                aria-disabled={disabled}
                onFocus={() => {
                    if (!active.current) {
                        active.current = true;
                        p.onFocus?.();
                        p.setProps?.({ n_focus: (p.n_focus ?? 0) + 1, ...event("focus") });
                    }
                }}
                onBlur={(ev) => {
                    if (ev.currentTarget.contains(ev.relatedTarget)) return;
                    active.current = false;
                    p.onBlur?.();
                    flush(editor, { n_blur: (p.n_blur ?? 0) + 1, ...event("blur") });
                }}
                onKeyDownCapture={(ev) => {
                    if (ev.key === "Escape" && fullscreen) expand(false);
                    if (
                        locked ||
                        ev.nativeEvent.isComposing ||
                        composing.current ||
                        ev.keyCode === 229 ||
                        (ev.key === "Enter" && !!root.current?.querySelector(".dac-rich-suggest")) ||
                        !editor.view.dom.contains(ev.target as Node) ||
                        !matchesSubmit(p.submitOn ?? "none", ev)
                    )
                        return;
                    ev.preventDefault();
                    ev.stopPropagation();
                    if (!ev.repeat)
                        flush(editor, {
                            value: output(editor, p.format),
                            n_submit: (p.n_submit ?? 0) + 1,
                            ...event("submit"),
                        });
                }}
            >
                {problem && <Alert type="error" title={problem} closable onClose={() => warn("")} />}
                {p.children ?? (
                    <>
                        {p.toolbar !== false && (!p.readOnly || p.toolbar != null) && <RichTextToolbar />}
                        <RichTextContent />
                        {p.bubbleMenu && (
                            <RichTextBubbleMenu items={Array.isArray(p.bubbleMenu) ? p.bubbleMenu : undefined} />
                        )}
                        {p.floatingMenu && (
                            <RichTextFloatingMenu items={Array.isArray(p.floatingMenu) ? p.floatingMenu : undefined} />
                        )}
                        {p.showCount && (
                            <RichTextFooter
                                showCount
                                showWords={typeof p.showCount === "object" && p.showCount.words}
                            />
                        )}
                    </>
                )}
            </div>
        </RichContext.Provider>
    );
}
