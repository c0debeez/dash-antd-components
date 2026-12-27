import { useCallback, useLayoutEffect, useRef } from "react";
import { useDashDraft } from "hooks/useDashDraft";
import type { DashBaseProps } from "props/shared/dash";

export const getEventValue = (value: unknown): unknown => {
    if (
        value &&
        typeof value === "object" &&
        "target" in value &&
        (value as { target?: { checked?: unknown; value?: unknown } }).target
    ) {
        const target = (
            value as {
                target: { checked?: unknown; type?: unknown; value?: unknown };
            }
        ).target;

        // Text-like inputs expose `checked: false` as well. Only checkbox
        // inputs should use that field; otherwise a typed string becomes false.
        if (target.type === "checkbox") {
            return target.checked;
        }
        if ("value" in target) {
            return target.value;
        }
        return target.checked;
    }

    return value;
};

type Props = Record<string, unknown>;
type Mode = "press" | "keyboard" | "value";

export function useDashValue(value: unknown, debounce: unknown, setProps: DashBaseProps["setProps"]) {
    const [local, setLocal] = useDashDraft(value);
    const pending = useRef<Props | null>(null);
    const timer = useRef<number | undefined>(undefined);
    const cancel = useCallback(() => {
        window.clearTimeout(timer.current);
        pending.current = null;
    }, []);
    const flush = useCallback(
        (updates: Props = {}) => {
            const draft = pending.current;
            cancel();
            if (draft || Object.keys(updates).length) setProps?.(draft ? { ...draft, ...updates } : updates);
        },
        [cancel, setProps]
    );

    // A Dash output supersedes any uncommitted browser edit.
    useLayoutEffect(() => cancel, [value, cancel]);
    const policy = useRef(debounce);
    useLayoutEffect(() => {
        if (policy.current !== debounce) flush();
        policy.current = debounce;
    }, [debounce, flush]);

    const change = useCallback(
        (next: unknown, related: Props = {}) => {
            setLocal(next);
            cancel();
            pending.current = { ...related, value: next };
            if (debounce === true) return;
            if (typeof debounce === "number" && Number.isFinite(debounce) && debounce > 0) {
                timer.current = window.setTimeout(() => flush(), debounce);
            } else flush();
        },
        [cancel, debounce, flush, setLocal]
    );
    return { local, change, flush };
}

/** Pickers serialize their engine value before staging a Dash update. */
export function usePickerEvents(props: DashBaseProps & { value?: unknown; debounce?: boolean | number }) {
    const { local, change, flush } = useDashValue(props.value, props.debounce, props.setProps);
    const counters = inputCounters(props as unknown as Props, "keyboard", flush);
    const onOpenChange = (open: boolean) => {
        if (!open && props.debounce === true) flush({ open });
        else props.setProps?.({ open });
    };
    return { value: local, change, counters, onOpenChange };
}

/** Use the adapter supported by the underlying control, independently of initial counter props. */
export function useDashInputEvents(props: Props, mode: Mode = "press"): Props {
    const { setProps } = props as unknown as DashBaseProps;
    const { local, change, flush } = useDashValue(props.value, props.debounce, setProps);
    if (!setProps) return {};
    const handlers: Props = {
        value: local,
        onChange: (value: unknown, ...args: unknown[]) => {
            if (typeof props.onChange === "function") props.onChange(value, ...args);
            change(getEventValue(value));
        },
    };
    if (mode === "value") return handlers;
    return { ...handlers, ...inputCounters(props, mode, flush) };
}

export function inputCounters(
    props: Props,
    mode: "press" | "keyboard" = "keyboard",
    flush = props.setProps as DashBaseProps["setProps"]
): Props {
    const handlers: Props = {};
    if (!flush) return handlers;
    handlers.onBlur = (...args: unknown[]) => {
        if (typeof props.onBlur === "function") props.onBlur(...args);
        flush({ n_blur: Number(props.n_blur ?? 0) + 1 });
    };
    const submit = (event: React.KeyboardEvent) => {
        if (event?.nativeEvent?.isComposing) return;
        flush({ n_submit: Number(props.n_submit ?? 0) + 1 });
    };
    if (mode === "press") handlers.onPressEnter = submit;
    else
        handlers.onKeyDown = (event: React.KeyboardEvent) => {
            if (typeof props.onKeyDown === "function") props.onKeyDown(event);
            if (event.key === "Enter") submit(event);
        };
    return handlers;
}
