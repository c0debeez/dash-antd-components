import { useCallback, useEffect, useLayoutEffect, useRef } from "react";
import type { DashBaseProps } from "props/shared/dash";

interface TypographyEvents {
    setProps: DashBaseProps["setProps"];
    n_copy: number;
    editing?: boolean;
    ellipsis?: unknown;
    ellipsisVisible?: boolean;
    ellipsisExpanded?: boolean;
}

export function useTypographyEvents({
    setProps,
    n_copy,
    editing,
    ellipsis,
    ellipsisVisible,
    ellipsisExpanded,
}: TypographyEvents) {
    const copies = useRef(n_copy);
    useLayoutEffect(() => {
        copies.current = n_copy;
    }, [n_copy]);
    const editingRef = useRef(editing);
    const ellipsisVisibleRef = useRef(ellipsisVisible);
    const ellipsisExpandedRef = useRef(ellipsisExpanded);
    useEffect(() => {
        editingRef.current = editing;
    }, [editing]);
    useEffect(() => {
        ellipsisVisibleRef.current = ellipsisVisible;
    }, [ellipsisVisible]);
    useEffect(() => {
        ellipsisExpandedRef.current = ellipsisExpanded;
    }, [ellipsisExpanded]);
    useEffect(() => {
        if (ellipsis) return;

        const resetState: { ellipsisVisible?: false; ellipsisExpanded?: false } = {};
        if (ellipsisVisibleRef.current) {
            ellipsisVisibleRef.current = false;
            resetState.ellipsisVisible = false;
        }
        if (ellipsisExpandedRef.current) {
            ellipsisExpandedRef.current = false;
            resetState.ellipsisExpanded = false;
        }
        if (Object.keys(resetState).length > 0) setProps?.(resetState);
    }, [ellipsis, setProps]);
    const onEditableChange = useCallback(
        (value: string) => {
            editingRef.current = false;
            setProps?.({ editableText: value, editing: false });
        },
        [setProps]
    );
    const onCopy = useCallback(() => setProps?.({ n_copy: ++copies.current }), [setProps]);
    const setEditing = useCallback(
        (value: boolean) => {
            if (editingRef.current === value) return;
            editingRef.current = value;
            setProps?.({ editing: value });
        },
        [setProps]
    );
    const onEditStart = useCallback(() => setEditing(true), [setEditing]);
    const onEditEnd = useCallback(() => setEditing(false), [setEditing]);
    const onEllipsisExpand = useCallback(
        (_event: React.MouseEvent<HTMLElement>, info: { expanded: boolean }) => {
            if (ellipsisExpandedRef.current === info.expanded) return;
            ellipsisExpandedRef.current = info.expanded;
            setProps?.({ ellipsisExpanded: info.expanded });
        },
        [setProps]
    );
    const onEllipsis = useCallback(
        (visible: boolean) => {
            if (ellipsisVisibleRef.current === visible) return;
            ellipsisVisibleRef.current = visible;
            setProps?.({ ellipsisVisible: visible });
        },
        [setProps]
    );
    return { onCopy, onEditableChange, onEditStart, onEditEnd, onEllipsis, onEllipsisExpand };
}
