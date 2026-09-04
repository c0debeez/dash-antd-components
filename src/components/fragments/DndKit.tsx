import { DragDropProvider as DndProvider, DragOverlay as DndOverlay, useDraggable, useDroppable } from "@dnd-kit/react";
import { useSortable } from "@dnd-kit/react/sortable";
import { KeyboardSensor, PointerActivationConstraints, PointerSensor } from "@dnd-kit/dom";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type {
    DndCollisionSnapshot,
    DndCoordinates,
    DndData,
    DndEntitySnapshot,
    DndEventSnapshot,
    DndEventType,
    DndIdentifier,
    DragDropProviderProps,
    DragOverlayProps,
    DraggableProps,
    DroppableProps,
    SortableProps,
} from "props/extensions/DndKit";

const DEFAULT_EVENT_TYPES: DndEventType[] = ["dragStart", "dragOver", "dragEnd"];

type UnknownRecord = Record<string, unknown>;

const asRecord = (value: unknown): UnknownRecord | null =>
    typeof value === "object" && value !== null ? (value as UnknownRecord) : null;

const asIdentifier = (value: unknown): DndIdentifier | null =>
    typeof value === "string" || typeof value === "number" ? value : null;

const asCoordinates = (value: unknown): DndCoordinates | null => {
    const record = asRecord(value);
    if (!record || typeof record.x !== "number" || typeof record.y !== "number") {
        return null;
    }
    return { x: record.x, y: record.y };
};

const cloneJsonValue = (value: unknown, visited = new WeakSet<object>(), depth = 0): unknown => {
    if (value === null || ["boolean", "number", "string"].includes(typeof value)) {
        return value;
    }
    if (depth > 16) {
        return null;
    }
    if (Array.isArray(value)) {
        return value.map((item) => cloneJsonValue(item, visited, depth + 1));
    }
    const record = asRecord(value);
    if (!record || visited.has(record)) {
        return null;
    }
    visited.add(record);
    return Object.fromEntries(
        Object.entries(record)
            .filter(([, item]) => !["function", "symbol", "undefined"].includes(typeof item))
            .map(([key, item]) => [key, cloneJsonValue(item, visited, depth + 1)])
    );
};

const serializeData = (value: unknown): DndData | null => {
    const cloned = cloneJsonValue(value);
    return asRecord(cloned);
};

const serializeEntity = (value: unknown): DndEntitySnapshot | null => {
    const entity = asRecord(value);
    const id = asIdentifier(entity?.id);
    if (!entity || id === null) {
        return null;
    }

    const type = asIdentifier(entity.type);
    const index = typeof entity.index === "number" ? entity.index : null;
    const initialIndex = typeof entity.initialIndex === "number" ? entity.initialIndex : null;
    const group = asIdentifier(entity.group);
    const initialGroup = asIdentifier(entity.initialGroup);

    return {
        id,
        type,
        data: serializeData(entity.data),
        ...(index === null ? {} : { index }),
        ...(initialIndex === null ? {} : { initialIndex }),
        ...(group === null ? {} : { group }),
        ...(initialGroup === null ? {} : { initialGroup }),
    };
};

const serializePosition = (value: unknown): DndEventSnapshot["position"] => {
    const position = asRecord(value);
    if (!position) {
        return null;
    }
    const current = asCoordinates(position.current);
    const initial = asCoordinates(position.initial);
    const delta = asCoordinates(position.delta);
    if (!current || !initial || !delta) {
        return null;
    }
    return {
        current,
        initial,
        previous: asCoordinates(position.previous),
        delta,
    };
};

const serializeCollisions = (value: unknown): DndCollisionSnapshot[] => {
    if (!Array.isArray(value)) {
        return [];
    }
    return value.flatMap((item) => {
        const collision = asRecord(item);
        const id = asIdentifier(collision?.id);
        if (
            !collision ||
            id === null ||
            typeof collision.priority !== "number" ||
            typeof collision.type !== "number" ||
            typeof collision.value !== "number"
        ) {
            return [];
        }
        return [
            {
                id,
                priority: collision.priority,
                type: collision.type,
                value: collision.value,
                data: serializeData(collision.data),
            },
        ];
    });
};

const serializeEvent = (type: DndEventType, value: unknown, operationValue?: unknown): DndEventSnapshot => {
    const event = asRecord(value);
    const operation = asRecord(operationValue) || asRecord(event?.operation);
    const status = asRecord(operation?.status);
    return {
        type,
        source: serializeEntity(operation?.source),
        target: serializeEntity(operation?.target),
        canceled: Boolean(event?.canceled ?? operation?.canceled),
        status: typeof status?.current === "string" ? status.current : null,
        position: serializePosition(operation?.position),
        transform: asCoordinates(operation?.transform),
        to: asCoordinates(event?.to),
        by: asCoordinates(event?.by),
        ...(type === "collision" ? { collisions: serializeCollisions(event?.collisions) } : {}),
        timestamp: Date.now(),
    };
};

const counterProp = (type: DndEventType) => {
    switch (type) {
        case "collision":
            return "n_collision";
        case "dragStart":
            return "n_drag_start";
        case "dragMove":
            return "n_drag_move";
        case "dragOver":
            return "n_drag_over";
        case "dragEnd":
            return "n_drag_end";
        default:
            return null;
    }
};

/** DragDropProvider runtime implementation. */
export const DragDropProvider = ({
    children,
    eventTypes = DEFAULT_EVENT_TYPES,
    dragMoveThrottle = 100,
    pointerActivationDistance,
    n_drag_start = 0,
    n_drag_move = 0,
    n_drag_over = 0,
    n_drag_end = 0,
    n_collision = 0,
    setProps,
}: DragDropProviderProps) => {
    const setPropsRef = useRef(setProps);
    const enabledEventsRef = useRef(new Set(eventTypes));
    const dragMoveThrottleRef = useRef(Math.max(dragMoveThrottle, 0));
    const moveTimerRef = useRef<number | null>(null);
    const pendingMoveRef = useRef<unknown>(null);
    const countersRef = useRef({
        n_drag_start,
        n_drag_move,
        n_drag_over,
        n_drag_end,
        n_collision,
    });
    const eventTypesKey = useMemo(() => eventTypes.join("\u0000"), [eventTypes]);
    const sensors = useMemo(
        () =>
            pointerActivationDistance === undefined
                ? undefined
                : [
                      PointerSensor.configure({
                          activationConstraints: [
                              new PointerActivationConstraints.Distance({
                                  value: Math.max(pointerActivationDistance, 0),
                              }),
                          ],
                      }),
                      KeyboardSensor,
                  ],
        [pointerActivationDistance]
    );

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        enabledEventsRef.current = new Set(eventTypesKey ? (eventTypesKey.split("\u0000") as DndEventType[]) : []);
    }, [eventTypesKey]);

    useEffect(() => {
        dragMoveThrottleRef.current = Math.max(dragMoveThrottle, 0);
    }, [dragMoveThrottle]);

    useEffect(() => {
        countersRef.current.n_drag_start = Math.max(countersRef.current.n_drag_start, n_drag_start);
        countersRef.current.n_drag_move = Math.max(countersRef.current.n_drag_move, n_drag_move);
        countersRef.current.n_drag_over = Math.max(countersRef.current.n_drag_over, n_drag_over);
        countersRef.current.n_drag_end = Math.max(countersRef.current.n_drag_end, n_drag_end);
        countersRef.current.n_collision = Math.max(countersRef.current.n_collision, n_collision);
    }, [n_drag_start, n_drag_move, n_drag_over, n_drag_end, n_collision]);

    const publish = useCallback((type: DndEventType, value: unknown, operation?: unknown) => {
        if (!enabledEventsRef.current.has(type)) {
            return;
        }
        const dragEvent = serializeEvent(type, value, operation);
        const counter = counterProp(type);
        const updates: UnknownRecord = {
            dragEvent,
        };
        if (counter) {
            countersRef.current[counter] += 1;
            updates[counter] = countersRef.current[counter];
        }
        if (type === "beforeDragStart") {
            updates.activeId = dragEvent.source?.id ?? null;
            updates.overId = dragEvent.target?.id ?? null;
            updates.status = "initializing";
        } else if (type === "dragStart" || type === "dragMove" || type === "dragOver") {
            updates.activeId = dragEvent.source?.id ?? null;
            updates.overId = dragEvent.target?.id ?? null;
            updates.status = "dragging";
        } else if (type === "dragEnd") {
            updates.activeId = null;
            updates.overId = null;
            updates.status = "idle";
        }
        setPropsRef.current?.(updates);
    }, []);

    const publishMove = useCallback(
        (value: unknown) => {
            pendingMoveRef.current = value;
            if (!enabledEventsRef.current.has("dragMove") || moveTimerRef.current !== null) {
                return;
            }
            const flush = () => {
                moveTimerRef.current = null;
                const pending = pendingMoveRef.current;
                pendingMoveRef.current = null;
                publish("dragMove", pending);
            };
            if (dragMoveThrottleRef.current === 0) {
                flush();
            } else {
                moveTimerRef.current = window.setTimeout(flush, dragMoveThrottleRef.current);
            }
        },
        [publish]
    );

    useEffect(
        () => () => {
            if (moveTimerRef.current !== null) {
                window.clearTimeout(moveTimerRef.current);
            }
        },
        []
    );

    const finishDrag = useCallback(
        (value: unknown) => {
            if (moveTimerRef.current !== null) {
                window.clearTimeout(moveTimerRef.current);
                moveTimerRef.current = null;
                pendingMoveRef.current = null;
            }
            publish("dragEnd", value);
        },
        [publish]
    );

    return (
        <DndProvider
            sensors={sensors}
            onBeforeDragStart={(event) => publish("beforeDragStart", event)}
            onCollision={(event, manager) => publish("collision", event, manager.dragOperation)}
            onDragStart={(event) => publish("dragStart", event)}
            onDragMove={publishMove}
            onDragOver={(event) => publish("dragOver", event)}
            onDragEnd={finishDrag}
        >
            {children}
        </DndProvider>
    );
};

const usePublishElementState = (setProps: ((props: UnknownRecord) => void) | undefined, current: UnknownRecord) => {
    const currentKey = JSON.stringify(current);
    const previousKeyRef = useRef(currentKey);
    useEffect(() => {
        if (currentKey === previousKeyRef.current) {
            return;
        }
        previousKeyRef.current = currentKey;
        setProps?.(current);
    }, [current, currentKey, setProps]);
};

const elementStyle = (style: React.CSSProperties | undefined, disabled: boolean, active: boolean) => ({
    cursor: disabled ? "not-allowed" : active ? "grabbing" : "grab",
    touchAction: "none",
    ...style,
});

const resolveSortableElement = (element: Element | null): Element | null => {
    if (!element) {
        return null;
    }
    const listItem = element.closest(".ant-listy-item");
    if (listItem) {
        return listItem;
    }
    const cell = element.closest("td, th");
    if (cell?.tagName === "TD") {
        return cell.closest("tr") ?? element;
    }
    return cell ?? element;
};

/** Draggable runtime implementation. */
export const Draggable = ({
    dragId,
    children,
    tag = "div",
    data,
    type,
    disabled = false,
    alignment,
    isDragging: previousDragging,
    isDropping: previousDropping,
    isDragSource: previousDragSource,
    setProps,
    loading_state,
    style,
    className,
    tabIndex,
    ...htmlProps
}: DraggableProps) => {
    void loading_state;
    void previousDragging;
    void previousDropping;
    void previousDragSource;
    const { ref, isDragging, isDropping, isDragSource } = useDraggable({
        id: dragId,
        data,
        type,
        disabled,
        alignment,
    });
    usePublishElementState(setProps, { isDragging, isDropping, isDragSource });
    return React.createElement(
        tag,
        {
            ...htmlProps,
            ref,
            className,
            style: elementStyle(style, disabled, isDragging),
            tabIndex: disabled ? tabIndex : (tabIndex ?? 0),
            "data-dnd-draggable": dragId,
            "data-dnd-state": isDropping ? "dropping" : isDragging ? "dragging" : "idle",
            ...(tag === "button" ? { type: "button" } : {}),
        },
        children
    );
};

/** Droppable runtime implementation. */
export const Droppable = ({
    dropId,
    children,
    tag = "div",
    data,
    type,
    accept,
    collisionPriority,
    disabled = false,
    isDropTarget: previousDropTarget,
    setProps,
    loading_state,
    style,
    className,
    ...htmlProps
}: DroppableProps) => {
    void loading_state;
    void previousDropTarget;
    const { ref, isDropTarget } = useDroppable({
        id: dropId,
        data,
        type,
        accept,
        collisionPriority,
        disabled,
    });
    usePublishElementState(setProps, { isDropTarget });
    return React.createElement(
        tag,
        {
            ...htmlProps,
            ref,
            className,
            style,
            "data-dnd-droppable": dropId,
            "data-dnd-state": isDropTarget ? "over" : "idle",
            ...(tag === "button" ? { type: "button" } : {}),
        },
        children
    );
};

/** Sortable runtime implementation. */
export const Sortable = ({
    sortableId,
    index,
    children,
    asChild = false,
    handle,
    handleAriaLabel = "Drag item",
    handleClassName,
    handleStyle,
    tag = "div",
    data,
    type,
    group,
    accept,
    collisionPriority,
    disabled = false,
    transition,
    alignment,
    isDragging: previousDragging,
    isDropping: previousDropping,
    isDragSource: previousDragSource,
    isDropTarget: previousDropTarget,
    setProps,
    loading_state,
    style,
    className,
    tabIndex,
    ...htmlProps
}: SortableProps) => {
    void loading_state;
    void previousDragging;
    void previousDropping;
    void previousDragSource;
    void previousDropTarget;
    const hasHandle = handle !== undefined && handle !== null;
    const [renderedElement, setRenderedElement] = useState<Element | null>(null);
    const [element, setElement] = useState<Element | null>(null);
    const handleRef = useRef<HTMLButtonElement | null>(null);
    const { isDragging, isDropping, isDragSource, isDropTarget } = useSortable({
        id: sortableId,
        index,
        element,
        handle: hasHandle ? handleRef : undefined,
        data,
        type,
        group,
        accept,
        collisionPriority,
        disabled,
        transition,
        alignment,
    });
    const fullyDisabled = disabled === true || (typeof disabled === "object" && disabled.draggable === true);
    const sortableStyle = elementStyle(style, fullyDisabled, isDragging);
    if (isDragging) {
        sortableStyle.position = "relative";
        sortableStyle.zIndex = 1;
    }
    if (hasHandle && style?.cursor === undefined) {
        sortableStyle.cursor = "default";
    }
    usePublishElementState(setProps, { isDragging, isDropping, isDragSource, isDropTarget });
    const setSortableElement = useCallback((node: Element | null) => {
        setRenderedElement(node);
        setElement(resolveSortableElement(node));
    }, []);
    useEffect(() => {
        if (!(element instanceof HTMLElement) || element === renderedElement) {
            return;
        }
        const previousCursor = element.style.cursor;
        const previousTouchAction = element.style.touchAction;
        if (!hasHandle) {
            element.style.cursor = fullyDisabled ? "not-allowed" : isDragging ? "grabbing" : "move";
        }
        element.style.touchAction = "none";
        return () => {
            element.style.cursor = previousCursor;
            element.style.touchAction = previousTouchAction;
        };
    }, [element, fullyDisabled, hasHandle, isDragging, renderedElement]);
    const elementProps = {
        ...htmlProps,
        ref: setSortableElement,
        className,
        style: sortableStyle,
        tabIndex: hasHandle || fullyDisabled ? tabIndex : (tabIndex ?? 0),
        "data-dnd-sortable": sortableId,
        "data-dnd-index": index,
        "data-dnd-state": isDropping ? "dropping" : isDragging ? "dragging" : isDropTarget ? "over" : "idle",
    };
    if (asChild && !hasHandle && React.isValidElement(children)) {
        const child = children as React.ReactElement<{
            className?: string;
            style?: React.CSSProperties;
            tabIndex?: number;
        }>;
        return React.cloneElement(child, {
            ...elementProps,
            className: [child.props.className, className].filter(Boolean).join(" ") || undefined,
            style: {
                ...child.props.style,
                ...sortableStyle,
            },
            tabIndex: fullyDisabled ? child.props.tabIndex : (child.props.tabIndex ?? tabIndex ?? 0),
        });
    }
    return React.createElement(
        tag,
        {
            ...elementProps,
            ...(tag === "button" ? { type: "button" } : {}),
        },
        hasHandle ? (
            <>
                {children}
                <button
                    ref={handleRef}
                    type="button"
                    aria-label={handleAriaLabel}
                    className={handleClassName}
                    disabled={fullyDisabled}
                    data-dnd-handle={sortableId}
                    style={{
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        flex: "0 0 auto",
                        touchAction: "none",
                        cursor: fullyDisabled ? "not-allowed" : isDragging ? "grabbing" : "grab",
                        ...handleStyle,
                    }}
                >
                    {handle}
                </button>
            </>
        ) : (
            children
        )
    );
};

/** DragOverlay runtime implementation. */
export const DragOverlay = ({
    children,
    tag = "div",
    disabled = false,
    dropAnimation,
    className,
    style,
}: DragOverlayProps) => (
    <DndOverlay tag={tag} disabled={disabled} dropAnimation={dropAnimation} className={className} style={style}>
        {children}
    </DndOverlay>
);
