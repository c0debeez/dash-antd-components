import React, { useEffect, useRef } from "react";
import type { HotkeyEventData, HotkeyProps } from "props/utilities/Hotkey";
import { getLoadingState, stringifyId } from "utils/dash3";
import { formatShortcut, useHotkey } from "utils/hotkey";

/** Register keyboard shortcuts and publish their activations to Dash. */
const Hotkey = ({
    keys,
    children,
    setProps,
    disabled = false,
    scope = "global",
    preventDefault = false,
    stopPropagation = false,
    allowInInput = false,
    repeat = false,
    trigger = "keydown",
    n_presses = 0,
    pressedKey: _pressedKey,
    shortcutLabel: _shortcutLabel,
    eventData: _eventData,
    id,
    loading_state,
    ...attributes
}: HotkeyProps) => {
    void _pressedKey;
    void _shortcutLabel;
    void _eventData;
    const root = useRef<HTMLDivElement>(null);
    const count = useRef(n_presses);
    const sequence = useRef(0);
    const loading = getLoadingState(loading_state);
    const label = (typeof keys === "string" ? [keys] : (keys ?? [])).map(formatShortcut).find(Boolean) ?? null;

    useEffect(() => {
        count.current = Math.max(count.current, n_presses);
    }, [n_presses]);
    const lastLabel = useRef<string | null>();
    useEffect(() => {
        if (setProps && lastLabel.current !== label) {
            lastLabel.current = label;
            setProps({ shortcutLabel: label });
        }
    }, [label, setProps]);

    useHotkey(
        {
            keys,
            disabled,
            preventDefault,
            stopPropagation,
            allowInInput,
            repeat,
            trigger,
            scopeRef: scope === "local" ? root : undefined,
        },
        (key, event) => {
            const eventData: HotkeyEventData = {
                schemaVersion: 1,
                source: "hotkey",
                name: "press",
                category: "interaction",
                sequence: ++sequence.current,
                timestamp: Date.now(),
                detail: {
                    shortcut: key,
                    key: event.key,
                    code: event.code,
                    trigger,
                    repeat: event.repeat,
                    ctrlKey: event.ctrlKey,
                    metaKey: event.metaKey,
                    altKey: event.altKey,
                    shiftKey: event.shiftKey,
                },
            };
            setProps?.({ n_presses: ++count.current, pressedKey: key, eventData });
        }
    );

    if (children == null) return null;
    return (
        <div
            {...attributes}
            id={id == null ? undefined : stringifyId(id)}
            ref={root}
            data-dash-is-loading={loading || undefined}
        >
            {children}
        </div>
    );
};

export default Hotkey;
