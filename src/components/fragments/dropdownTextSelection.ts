import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import type { DropdownProps, DropdownSelectionRect } from "props/navigation/Dropdown";

interface SelectionSnapshot {
    text: string;
    rect: DropdownSelectionRect;
}

function readSelection(region: HTMLElement, minLength: number) {
    const selection = window.getSelection();
    if (!selection?.rangeCount || selection.isCollapsed) return null;
    const range = selection.getRangeAt(0);
    if (!region.contains(range.commonAncestorContainer)) return null;
    const text = selection.toString().trim();
    if (text.length < minLength) return null;
    const { left, top, width, height } = range.getBoundingClientRect();
    return width && height ? { text, rect: { left, top, width, height } } : null;
}

export function useDropdownTextSelection(
    enabled: boolean,
    minLength: number,
    count: number,
    setProps: DropdownProps["setProps"]
) {
    const regionRef = useRef<HTMLDivElement>(null);
    const popupPointer = useRef<Event>(undefined);
    const snapshotRef = useRef<SelectionSnapshot | null>(null);
    const [snapshot, setSnapshot] = useState<SelectionSnapshot | null>(null);
    const countRef = useRef(count);
    const publish = useRef(setProps);
    useLayoutEffect(() => {
        countRef.current = count;
    }, [count]);
    useLayoutEffect(() => {
        publish.current = setProps;
    }, [setProps]);

    const dismiss = useCallback((notify = true) => {
        if (!snapshotRef.current) return;
        snapshotRef.current = null;
        setSnapshot(null);
        if (notify) publish.current?.({ open: false, openChangeSource: "trigger" });
    }, []);

    useEffect(() => {
        const region = regionRef.current;
        if (!enabled || !region) {
            dismiss(false);
            return;
        }
        let frame = 0;
        let selecting = false;
        let ignore = false;
        const measure = () => {
            frame = 0;
            if (selecting || ignore) return;
            const next = readSelection(region, minLength);
            if (!next) {
                dismiss();
                return;
            }
            const prev = snapshotRef.current;
            if (
                prev?.text === next.text &&
                prev.rect.left === next.rect.left &&
                prev.rect.top === next.rect.top &&
                prev.rect.width === next.rect.width &&
                prev.rect.height === next.rect.height
            ) {
                return;
            }
            snapshotRef.current = next;
            setSnapshot(next);
            publish.current?.({
                open: true,
                openChangeSource: "trigger",
                selectedText: next.text,
                selectionRect: next.rect,
                n_selections: ++countRef.current,
            });
        };
        const schedule = () => {
            if (!frame && !ignore) frame = requestAnimationFrame(measure);
        };
        const onPointerDown = (event: PointerEvent) => {
            if (!event.isPrimary) return;
            selecting = event.button === 0 && event.target instanceof Node && region.contains(event.target);
            ignore = !selecting;
            // A menu click can collapse the browser selection before the click handler reads it.
            const inPopup = popupPointer.current === event;
            popupPointer.current = undefined;
            if (!inPopup) dismiss();
        };
        const onPointerEnd = (event: PointerEvent) => {
            if (selecting || (event.target instanceof Node && region.contains(event.target) && !ignore)) {
                selecting = false;
                schedule();
            }
        };
        const onKeyDown = (event: KeyboardEvent) => {
            if (event.key === "Escape" && snapshotRef.current) {
                ignore = true;
                dismiss();
            }
        };
        const onKeyUp = (event: KeyboardEvent) => {
            if (
                event.shiftKey &&
                (event.key.startsWith("Arrow") || ["Home", "End", "PageUp", "PageDown"].includes(event.key))
            ) {
                ignore = false;
                schedule();
            }
        };
        const onScroll = (event: Event) => {
            if (
                snapshotRef.current &&
                (event.target === window ||
                    (event.target instanceof Node && (event.target.contains(region) || region.contains(event.target))))
            ) {
                ignore = true;
                dismiss();
            }
        };
        const onResize = () => {
            if (!snapshotRef.current) return;
            ignore = true;
            dismiss();
        };

        document.addEventListener("selectionchange", schedule);
        document.addEventListener("pointerdown", onPointerDown);
        document.addEventListener("pointerup", onPointerEnd);
        document.addEventListener("pointercancel", onPointerEnd);
        document.addEventListener("keydown", onKeyDown);
        document.addEventListener("keyup", onKeyUp);
        window.addEventListener("scroll", onScroll, true);
        window.addEventListener("resize", onResize);
        return () => {
            cancelAnimationFrame(frame);
            document.removeEventListener("selectionchange", schedule);
            document.removeEventListener("pointerdown", onPointerDown);
            document.removeEventListener("pointerup", onPointerEnd);
            document.removeEventListener("pointercancel", onPointerEnd);
            document.removeEventListener("keydown", onKeyDown);
            document.removeEventListener("keyup", onKeyUp);
            window.removeEventListener("scroll", onScroll, true);
            window.removeEventListener("resize", onResize);
        };
    }, [dismiss, enabled, minLength]);

    const markPopupPointer = (event: Event) => {
        popupPointer.current = event;
    };
    return { regionRef, markPopupPointer, snapshot, snapshotRef, dismiss };
}
