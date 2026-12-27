import React, { useCallback, useLayoutEffect, useRef, useState } from "react";
import AntdInput from "antd/es/input";
import type { TextAreaRef } from "antd/es/input/TextArea";
import { inputCounters, useDashValue } from "../../../../hooks/useDashInputEvents";
import { TextAreaInputProps } from "props/shared/compound";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { clampSelection, getInsertion, matchesSubmit } from "./textAreaEditing";

/** Input.TextArea */
const TextAreaInput = ({
    loading_state,
    selection,
    trackSelection,
    insertText,
    focusRequest,
    submitOn,
    setProps,
    ...props
}: TextAreaInputProps) => {
    const inputRef = useRef<TextAreaRef>(null);
    const getInput = () => inputRef.current?.resizableTextArea?.textArea;
    const lastInsertion = useRef<string | number>(undefined);
    const lastFocus = useRef<string | number>(undefined);
    const reported = useRef(selection);
    const [composing, setComposing] = useState(false);
    const initial = useRef(props.defaultValue ?? "");
    const { local, change, flush } = useDashValue(
        props.value === undefined ? initial.current : props.value,
        props.debounce,
        setProps
    );
    const { onBlur } = inputCounters(
        props as unknown as Record<string, unknown>,
        "press",
        setProps ? flush : undefined
    );
    const antdProps = resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
        typeof AntdInput.TextArea
    >;
    const reportSelection = useCallback(
        (input: HTMLTextAreaElement) => {
            if (!trackSelection) return;
            const next = { start: input.selectionStart, end: input.selectionEnd };
            if (reported.current?.start === next.start && reported.current?.end === next.end) return;
            reported.current = next;
            setProps?.({ selection: next });
        },
        [setProps, trackSelection]
    );

    const start = selection?.start;
    const end = selection?.end;
    useLayoutEffect(() => {
        const input = getInput();
        if (!input || start === undefined || end === undefined) return;
        const range = clampSelection(start, end, input.value.length);
        if (!range) return;
        reported.current = range;
        input.setSelectionRange(range.start, range.end);
    }, [start, end]);

    useLayoutEffect(() => {
        const input = getInput();
        if (!input || input.disabled || !focusRequest || focusRequest.requestId === lastFocus.current) return;
        lastFocus.current = focusRequest.requestId;
        input.focus({ preventScroll: focusRequest.preventScroll });
        if (focusRequest.cursor) {
            const offset = focusRequest.cursor === "end" ? input.value.length : 0;
            input.setSelectionRange(offset, offset);
            reportSelection(input);
        }
    }, [focusRequest, props.disabled, reportSelection]);

    useLayoutEffect(() => {
        if (insertText == null) {
            lastInsertion.current = undefined;
            return;
        }
        const key = typeof insertText === "string" ? `text:${insertText}` : insertText.requestId;
        if (composing || key === undefined || lastInsertion.current === key) return;
        const frame = requestAnimationFrame(() => {
            const input = getInput();
            if (!input || input.disabled || input.readOnly) return;
            lastInsertion.current = key;
            const request = typeof insertText === "string" ? { text: insertText, focus: true } : insertText;
            const { range, replacement } = getInsertion(input, request);
            if (request.focus !== false) input.focus({ preventScroll: true });
            const previous = input.value;
            // setRangeText preserves native edit semantics without updating React's value tracker.
            input.setRangeText(replacement, range.start, range.end, "end");
            if (input.value !== previous) {
                input.dispatchEvent(new Event("input", { bubbles: true }));
                flush();
            }
            reportSelection(input);
        });
        return () => cancelAnimationFrame(frame);
    }, [insertText, composing, props.disabled, props.readOnly, flush, reportSelection]);

    return (
        <AntdInput.TextArea
            {...antdProps}
            ref={inputRef}
            {...(setProps ? { value: String(local ?? ""), defaultValue: undefined } : {})}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            onChange={(event) => {
                antdProps.onChange?.(event);
                if (setProps) change(event.target.value);
            }}
            onBlur={typeof onBlur === "function" ? (onBlur as typeof antdProps.onBlur) : antdProps.onBlur}
            onSelect={(event) => {
                antdProps.onSelect?.(event);
                reportSelection(event.currentTarget);
            }}
            onCompositionStart={(event) => {
                antdProps.onCompositionStart?.(event);
                setComposing(true);
            }}
            onCompositionEnd={(event) => {
                antdProps.onCompositionEnd?.(event);
                setComposing(false);
            }}
            onKeyDown={(event) => {
                antdProps.onKeyDown?.(event);
                if (
                    !setProps ||
                    event.defaultPrevented ||
                    composing ||
                    event.nativeEvent.isComposing ||
                    event.keyCode === 229 ||
                    !matchesSubmit(submitOn, event)
                )
                    return;
                if (submitOn) event.preventDefault();
                if (submitOn && event.repeat) return;
                flush({ value: event.currentTarget.value, n_submit: Number(props.n_submit ?? 0) + 1 });
            }}
        />
    );
};

export default TextAreaInput;
