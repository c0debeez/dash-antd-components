import type React from "react";
import type { DashBaseProps } from "props/shared/dash";

export interface ShortcutEventData {
    schemaVersion: 1;
    source: "shortcut";
    name: "press";
    category: "interaction";
    sequence: number;
    timestamp: number;
    detail: {
        shortcut: string;
        key: string;
        code: string;
        trigger: "keydown" | "keyup";
        repeat: boolean;
        ctrlKey: boolean;
        metaKey: boolean;
        altKey: boolean;
        shiftKey: boolean;
    };
}

export interface ShortcutProps extends DashBaseProps {
    /** Shortcut or list of shortcuts. Use `mod+k` for Command on macOS and Ctrl on Windows/Linux, or specify `cmd` (Meta) or `ctrl` explicitly. */
    keys: string | string[];
    /** Optional content. Local shortcuts apply only within this container. */
    children?: React.ReactNode;
    /** Whether to disable shortcut matching. */
    disabled?: boolean;
    /** Listen globally, or only for events within children. */
    scope?: "global" | "local";
    /** Prevent the browser's default behavior for matched shortcuts. */
    preventDefault?: boolean;
    /** Stop propagation of matched shortcuts. */
    stopPropagation?: boolean;
    /** Allow shortcuts in text inputs, selects, and editable content. */
    allowInInput?: boolean;
    /** Whether to match repeated keydown events while a key is held. */
    repeat?: boolean;
    /** Native keyboard event used to activate the shortcut. */
    trigger?: "keydown" | "keyup";
    /** Number of matching shortcut activations. Read-only. */
    n_presses?: number;
    /** Most recently matched shortcut in normalized syntax. Read-only. */
    pressedKey?: string | null;
    /** First valid shortcut formatted for the browser's platform. Read-only. */
    shortcutLabel?: string | null;
    /** JSON-safe record of the most recent shortcut activation. Read-only. */
    eventData?: ShortcutEventData | null;
}
