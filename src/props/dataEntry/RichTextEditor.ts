import type React from "react";
import type { DashBaseProps, DashStyle, DebounceProps, PersistenceProps } from "props/shared/dash";

type Item = string | { type: string; levels?: number[]; colors?: string[]; label?: string; disabled?: boolean };
type Groups = Item[][];
type Slots =
    | "root"
    | "toolbar"
    | "controlsGroup"
    | "control"
    | "content"
    | "editor"
    | "placeholder"
    | "bubbleMenu"
    | "floatingMenu"
    | "footer"
    | "counter"
    | "codeBlock"
    | "table"
    | "image";
type ToolbarOptions = {
    /** Grouped controls. */
    items?: Groups;
    /** Default set of controls. */
    preset?: "minimal" | "basic" | "full";
    /** Stick the toolbar to the nearest scrolling container. */
    sticky?: boolean;
    /** Sticky offset in pixels. */
    stickyOffset?: number;
    /** Appearance of controls. */
    variant?: "text" | "default";
    /** Button size. */
    size?: "small" | "middle" | "large";
    /** Allow multiple rows. */
    wrap?: boolean;
    /** Collapse excess controls into a menu. */
    overflow?: boolean;
    /** Display action labels on hover. */
    showTooltip?: boolean;
    /** Include shortcuts in tooltips. */
    showShortcuts?: boolean;
};
interface Part extends DashBaseProps {
    /** Custom content in this slot. */
    children?: React.ReactNode;
}
export interface RichTextEditorProps extends Part, PersistenceProps, DebounceProps {
    /** Controlled document in the selected format. */
    value?: string | Record<string, unknown>;
    /** Initial document when value is omitted. */
    defaultValue?: string | Record<string, unknown>;
    /** Input and output encoding. Defaults to HTML. */
    format?: "html" | "json" | "markdown";
    /** Placeholder for an empty document. */
    placeholder?: string;
    /** Disable editing and controls. */
    disabled?: boolean;
    /** Display the document without editing. */
    readOnly?: boolean;
    /** Focus the document on mount. */
    autoFocus?: boolean;
    /** Editor and control size. */
    size?: "small" | "middle" | "large";
    /** Editor appearance. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Form validation status. */
    status?: "error" | "warning";
    /** Content height. */
    height?: number | string;
    /** Minimum content height in pixels or CSS units. */
    minHeight?: number | string;
    /** Maximum content height before scrolling. */
    maxHeight?: number | string;
    /** Maximum number of characters. */
    maxLength?: number;
    /** Display character count and optionally word count. */
    showCount?: boolean | { words?: boolean };
    /** Submit shortcut. Enter inserts a paragraph by default. */
    submitOn?: "none" | "enter" | "ctrl+enter" | "mod+enter";
    /** Toolbar preset, grouped actions or layout options. Defaults to basic. */
    toolbar?: boolean | "basic" | "minimal" | "full" | Groups | ToolbarOptions;
    /** Selection menu actions. */
    bubbleMenu?: boolean | string[];
    /** Empty paragraph actions. */
    floatingMenu?: boolean | string[];
    /** Optional image upload URL, file field, MIME types and size limit in bytes. */
    image?: { uploadUrl?: string; name?: string; accept?: string[]; maxSize?: number; allowBase64?: boolean };
    /** Labels indexed by action name. */
    labels?: Record<string, string>;
    /** Names suggested after typing @. */
    mentions?: string[];
    /** Actions suggested after typing a slash at the start of a paragraph. */
    slashCommand?: boolean | string[];
    /** One-shot edit. Change commandId to repeat a command. Positions use ProseMirror offsets. */
    command?: {
        action: string;
        commandId: string | number;
        text?: string;
        content?: string | Record<string, unknown>;
        src?: string;
        href?: string;
        from?: number;
        to?: number;
    };
    /** Report changes to the selection. */
    trackSelection?: boolean;
    /** Last reported selection. */
    selection?: { from: number; to: number; empty: boolean; text: string };
    /** Publish document statistics on committed edits. */
    trackStats?: boolean;
    /** Whether the last committed document is empty. */
    isEmpty?: boolean;
    /** Number of characters. */
    characterCount?: number;
    /** Number of words. */
    wordCount?: number;
    /** Focus count. */
    n_focus?: number;
    /** Optional focus, blur, submit, update, error and upload event subscriptions. */
    events?: string[];
    /** Most recent subscribed event. */
    eventData?: { name: string; detail: Record<string, unknown>; timestamp: number };
    /** Inline styles keyed by semantic slot. */
    styles?: Partial<Record<Slots, DashStyle>>;
    /** CSS classes keyed by semantic slot. */
    classNames?: Partial<Record<Slots, string>>;
}
export interface RichTextToolbarProps extends Part, ToolbarOptions {}
export interface RichTextControlsGroupProps extends Part {
    /** Action names or control descriptors. */
    items?: Item[];
}
export interface RichTextControlProps extends Part {
    /** Registered editor action. */
    action: string;
    /** Accessible label. */
    label?: string;
    /** Disable this action. */
    disabled?: boolean;
    /** Available heading levels. */
    levels?: number[];
    /** Preset colors. */
    colors?: string[];
}
export type RichTextContentProps = DashBaseProps;
export interface RichTextBubbleMenuProps extends Part {
    /** Actions shown on text selection. */
    items?: string[];
}
export interface RichTextFloatingMenuProps extends Part {
    /** Actions shown on an empty paragraph. */
    items?: string[];
}
export interface RichTextFooterProps extends Part {
    /** Display character count. */
    showCount?: boolean;
    /** Include word count. */
    showWords?: boolean;
}
