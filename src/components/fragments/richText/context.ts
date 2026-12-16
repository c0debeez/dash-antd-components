import React from "react";
import type { Editor } from "@tiptap/core";
import { stringifyId } from "utils/dash3";
import type { DashBaseProps } from "props/shared/dash";
import type { RichTextEditorProps, RichTextToolbarProps } from "props/extensions/RichTextEditor";

export type Part<T> = Omit<T, "setProps">;
export type Props = RichTextEditorProps & {
    onChange?: (value: unknown) => void;
    onBlur?: () => void;
    onFocus?: () => void;
};
export type Options = Part<RichTextToolbarProps>;
export type Slot = keyof NonNullable<Props["styles"]>;
export type Group = NonNullable<Options["items"]>[number];
export type Context = {
    editor: Editor;
    props: Props;
    locked: boolean;
    source: boolean;
    toggleSource: () => void;
    fullscreen: boolean;
    toggleFullscreen: () => void;
    popup: () => HTMLElement;
    label: (key: string, en: string, zh: string) => string;
    upload: (file: File) => void;
    error: (message: string) => void;
};
export const RichContext = React.createContext<Context | null>(null);
export const ToolbarContext = React.createContext<Options>({});
export function slot(props: Props, name: Slot, part: Partial<DashBaseProps> = {}, base: React.CSSProperties = {}) {
    const { id, className, style, role, lang, dir, tabIndex, hidden } = part;
    return {
        ...Object.fromEntries(Object.entries(part).filter(([k]) => /^(aria|data)-/.test(k))),
        id: id == null ? undefined : stringifyId(id),
        role,
        lang,
        dir,
        tabIndex,
        hidden,
        className: ["dac-rich-text-" + name, props.classNames?.[name], className].filter(Boolean).join(" "),
        style: { ...base, ...props.styles?.[name], ...style } as React.CSSProperties,
    };
}
