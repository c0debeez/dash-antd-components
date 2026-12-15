import { useEffect, useRef } from "react";
import type { RefObject } from "react";

const modifiers = ["ctrl", "alt", "shift", "meta", "mod"] as const;
type Modifier = (typeof modifiers)[number];

const aliases = new Map([
    ["control", "ctrl"],
    ["option", "alt"],
    ["cmd", "meta"],
    ["command", "meta"],
    ["esc", "escape"],
    ["return", "enter"],
    ["spacebar", "space"],
    ["plus", "+"],
    ["up", "arrowup"],
    ["down", "arrowdown"],
    ["left", "arrowleft"],
    ["right", "arrowright"],
]);

const normalizeKey = (value: string) => {
    if (value === " ") return "space";
    const key = value.trim().toLowerCase();
    return aliases.get(key) ?? key;
};

const isModifier = (part: string): part is Modifier => (modifiers as readonly string[]).includes(part);

const isApplePlatform = () =>
    typeof navigator !== "undefined" && /Mac|iPhone|iPad|iPod/i.test(navigator.platform || navigator.userAgent);

export function parseShortcut(shortcut: string) {
    if (typeof shortcut !== "string") return undefined;
    const parts = shortcut.split("+").map(normalizeKey);
    if (!parts.length || parts.some((part) => !part) || new Set(parts).size !== parts.length) return undefined;
    const key = parts[parts.length - 1];
    const required = parts.slice(0, -1).filter(isModifier);
    if (isModifier(key) || required.length !== parts.length - 1) return undefined;
    const ordered = modifiers.filter((modifier) => required.includes(modifier));
    return { key, modifiers: ordered, normalized: [...ordered, key === "+" ? "plus" : key].join("+") };
}

/** Format a shortcut using the same platform-specific modifier as the matcher. */
export function formatShortcut(shortcut: string): string {
    const parsed = parseShortcut(shortcut);
    if (!parsed) return "";
    const apple = isApplePlatform();
    const labels = {
        ctrl: apple ? "\u2303" : "Ctrl",
        alt: apple ? "\u2325" : "Alt",
        shift: apple ? "\u21E7" : "Shift",
        meta: apple ? "\u2318" : "Meta",
        mod: apple ? "\u2318" : "Ctrl",
    };
    const key = parsed.key.replace(/^arrow/, "");
    return [...parsed.modifiers.map((modifier) => labels[modifier]), key[0].toUpperCase() + key.slice(1)].join(" ");
}

type Shortcut = NonNullable<ReturnType<typeof parseShortcut>>;

export const matches = (shortcut: Shortcut, event: KeyboardEvent) => {
    if (shortcut.key !== normalizeKey(event.key)) return false;
    const required = new Set(
        shortcut.modifiers.map((modifier) => (modifier === "mod" ? (isApplePlatform() ? "meta" : "ctrl") : modifier))
    );
    return (
        required.has("ctrl") === event.ctrlKey &&
        required.has("alt") === event.altKey &&
        required.has("shift") === event.shiftKey &&
        required.has("meta") === event.metaKey
    );
};

const isInput = (path: EventTarget[]) =>
    path.some(
        (target) =>
            (target instanceof HTMLElement && target.isContentEditable) ||
            (target instanceof Element && target.matches("input, textarea, select, [role=textbox], [role=combobox]"))
    );

type KeyTrigger = "keydown" | "keyup";
export interface ShortcutOptions {
    keys?: string | readonly string[] | false;
    disabled?: boolean;
    preventDefault?: boolean;
    stopPropagation?: boolean;
    allowInInput?: boolean;
    repeat?: boolean;
    trigger?: KeyTrigger;
    scopeRef?: RefObject<HTMLElement>;
}

interface Registration {
    options: ShortcutOptions;
    shortcuts: Shortcut[];
    onPress: (key: string, event: KeyboardEvent) => void;
}

const registrations = {
    keydown: new Set<Registration>(),
    keyup: new Set<Registration>(),
};

const handleKey = (event: KeyboardEvent) => {
    if (event.defaultPrevented || event.isComposing || event.keyCode === 229 || event.getModifierState?.("AltGraph"))
        return;
    const path = event.composedPath();
    const fromInput = isInput(path);
    let active: { registration: Registration; key: string; depth: number } | undefined;
    for (const registration of registrations[event.type as KeyTrigger]) {
        const { options, shortcuts } = registration;
        if ((fromInput && !options.allowInInput) || (event.repeat && !options.repeat)) continue;
        const depth = options.scopeRef
            ? options.scopeRef.current
                ? path.indexOf(options.scopeRef.current)
                : -1
            : Number.POSITIVE_INFINITY;
        if (depth < 0 || (active && depth > active.depth)) continue;
        const match = shortcuts.find((shortcut) => matches(shortcut, event));
        if (match) active = { registration, key: match.normalized, depth };
    }
    if (!active) return;
    const { options, onPress } = active.registration;
    if (options.preventDefault) event.preventDefault();
    if (options.stopPropagation) event.stopPropagation();
    onPress(active.key, event);
};

/** Register a shortcut; the closest local scope wins, then the last registered matching listener. */
export function useShortcut(options: ShortcutOptions, onPress: Registration["onPress"]) {
    const {
        keys,
        disabled,
        trigger = "keydown",
        preventDefault,
        stopPropagation,
        allowInInput,
        repeat,
        scopeRef,
    } = options;
    const signature = JSON.stringify(typeof keys === "string" ? [keys] : keys || []);
    const handler = useRef(onPress);
    useEffect(() => {
        handler.current = onPress;
    }, [onPress]);

    useEffect(() => {
        if (disabled) return;
        const shortcuts = (JSON.parse(signature) as string[])
            .map(parseShortcut)
            .filter((shortcut): shortcut is Shortcut => Boolean(shortcut));
        if (!shortcuts.length) return;

        const listeners = registrations[trigger];
        const registration = {
            options: { preventDefault, stopPropagation, allowInInput, repeat, scopeRef },
            shortcuts,
            onPress: (key: string, event: KeyboardEvent) => handler.current(key, event),
        };
        if (!listeners.size) document.addEventListener(trigger, handleKey);
        listeners.add(registration);
        return () => {
            listeners.delete(registration);
            if (!listeners.size) document.removeEventListener(trigger, handleKey);
        };
    }, [signature, disabled, trigger, preventDefault, stopPropagation, allowInInput, repeat, scopeRef]);
}
