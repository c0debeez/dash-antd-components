import { RestrictToHorizontalAxis, RestrictToVerticalAxis } from "@dnd-kit/abstract/modifiers";
import { DragDropProvider as DndProvider, DragOverlay as DndOverlay, useDraggable, useDroppable } from "@dnd-kit/react";
import { useSortable } from "@dnd-kit/react/sortable";
import { Feedback, KeyboardSensor, PointerActivationConstraints, PointerSensor } from "@dnd-kit/dom";
import { RestrictToElement } from "@dnd-kit/dom/modifiers";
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
import { getLoadingState } from "utils/dash3";
import "./DndKit.css";

const DEFAULT_EVENT_TYPES: DndEventType[] = ["dragEnd"];
const HANDLE_CHILD_TAGS = new Set(["article", "button", "div", "li", "section", "span"]);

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
    if (value === null || ["boolean", "string"].includes(typeof value)) {
        return value;
    }
    if (typeof value === "number") return Number.isFinite(value) ? value : null;
    if (depth > 16) {
        return null;
    }
    const record = asRecord(value);
    if (!record || visited.has(record)) {
        return null;
    }
    visited.add(record);
    if (Array.isArray(value)) {
        const result = value.map((item) => cloneJsonValue(item, visited, depth + 1));
        visited.delete(record);
        return result;
    }
    if (![Object.prototype, null].includes(Object.getPrototypeOf(record))) return null;
    const result = Object.fromEntries(
        Object.entries(record)
            .filter(([, item]) => !["function", "symbol", "undefined"].includes(typeof item))
            .map(([key, item]) => [key, cloneJsonValue(item, visited, depth + 1)])
    );
    visited.delete(record);
    return result;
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

/** DragDropProvider runtime implementation. */
export const DragDropProvider = ({
    children,
    eventTypes = DEFAULT_EVENT_TYPES,
    publishState = true,
    dragMoveThrottle = 50,
    pointerActivationDistance,
    axis,
    boundarySelector,
    setProps,
}: DragDropProviderProps) => {
    const setPropsRef = useRef(setProps);
    const enabledEventsRef = useRef(new Set(eventTypes));
    const publishStateRef = useRef(publishState);
    publishStateRef.current = publishState;
    const dragMoveThrottleRef = useRef(Math.max(dragMoveThrottle, 0));
    const moveTimerRef = useRef<number | null>(null);
    // dnd-kit supplies an operation snapshot; defer JSON conversion until this sample is published.
    const pendingMoveRef = useRef<unknown>(null);
    const lastMovePublishedAtRef = useRef<number | null>(null);
    const stateRef = useRef({
        activeId: null as DndIdentifier | null,
        overId: null as DndIdentifier | null,
        status: "idle",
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
    const modifiers = useMemo(() => {
        const axisModifier =
            axis === "vertical" ? RestrictToVerticalAxis : axis === "horizontal" ? RestrictToHorizontalAxis : null;
        const boundaryModifier = boundarySelector
            ? RestrictToElement.configure({
                  element: ({ source }) => {
                      try {
                          return source?.element?.closest(boundarySelector) ?? null;
                      } catch {
                          return null;
                      }
                  },
              })
            : null;
        return axisModifier || boundaryModifier
            ? [axisModifier, boundaryModifier].filter((modifier) => modifier !== null)
            : undefined;
    }, [axis, boundarySelector]);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        enabledEventsRef.current = new Set(eventTypesKey ? (eventTypesKey.split("\u0000") as DndEventType[]) : []);
    }, [eventTypesKey]);

    useEffect(() => {
        dragMoveThrottleRef.current = Math.max(dragMoveThrottle, 0);
    }, [dragMoveThrottle]);

    const publish = useCallback(
        (type: DndEventType, value: unknown, operation?: unknown, snapshot?: DndEventSnapshot) => {
            const publishEvent = enabledEventsRef.current.has(type);
            const updateState =
                type === "beforeDragStart" || type === "dragStart" || type === "dragOver" || type === "dragEnd";
            if (!publishEvent && !updateState) {
                return;
            }
            const dragEvent = publishEvent ? (snapshot ?? serializeEvent(type, value, operation)) : undefined;
            const currentOperation = asRecord(operation) || asRecord(asRecord(value)?.operation);
            const sourceId = dragEvent?.source?.id ?? asIdentifier(asRecord(currentOperation?.source)?.id);
            const targetId = dragEvent?.target?.id ?? asIdentifier(asRecord(currentOperation?.target)?.id);
            const updates: UnknownRecord = publishEvent ? { dragEvent } : {};
            let nextState = stateRef.current;
            if (type === "beforeDragStart") {
                nextState = {
                    activeId: sourceId,
                    overId: targetId,
                    status: "initializing",
                };
            } else if (type === "dragStart" || type === "dragOver") {
                nextState = {
                    activeId: sourceId,
                    overId: targetId,
                    status: "dragging",
                };
            } else if (type === "dragEnd") {
                nextState = { activeId: null, overId: null, status: "idle" };
            }
            if (
                nextState.activeId !== stateRef.current.activeId ||
                nextState.overId !== stateRef.current.overId ||
                nextState.status !== stateRef.current.status
            ) {
                if (publishStateRef.current) Object.assign(updates, nextState);
                stateRef.current = nextState;
            }
            if (Object.keys(updates).length > 0) {
                setPropsRef.current?.(updates);
            }
        },
        []
    );

    const publishMove = useCallback(
        (value: unknown) => {
            if (!enabledEventsRef.current.has("dragMove")) {
                return;
            }
            pendingMoveRef.current = value;
            if (moveTimerRef.current !== null) {
                return;
            }
            const flush = () => {
                moveTimerRef.current = null;
                const pending = pendingMoveRef.current;
                pendingMoveRef.current = null;
                lastMovePublishedAtRef.current = performance.now();
                if (pending) publish("dragMove", pending);
            };
            const elapsed =
                lastMovePublishedAtRef.current === null
                    ? dragMoveThrottleRef.current
                    : performance.now() - lastMovePublishedAtRef.current;
            const remaining = Math.max(dragMoveThrottleRef.current - elapsed, 0);
            if (remaining === 0) {
                flush();
            } else {
                moveTimerRef.current = window.setTimeout(flush, remaining);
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
            }
            pendingMoveRef.current = null;
            lastMovePublishedAtRef.current = null;
            publish("dragEnd", value);
        },
        [publish]
    );

    return (
        <DndProvider
            sensors={sensors}
            modifiers={modifiers}
            // dnd-kit waits for React rendering when these callbacks are present, even if they do nothing.
            onBeforeDragStart={
                publishState || eventTypes.includes("beforeDragStart")
                    ? (event) => publish("beforeDragStart", event)
                    : undefined
            }
            onCollision={
                eventTypes.includes("collision")
                    ? (event, manager) => publish("collision", event, manager.dragOperation)
                    : undefined
            }
            onDragStart={
                publishState || eventTypes.includes("dragStart") ? (event) => publish("dragStart", event) : undefined
            }
            onDragMove={eventTypes.includes("dragMove") ? publishMove : undefined}
            onDragOver={
                publishState || eventTypes.includes("dragOver") ? (event) => publish("dragOver", event) : undefined
            }
            onDragEnd={
                publishState || eventTypes.includes("dragEnd") || eventTypes.includes("dragMove")
                    ? finishDrag
                    : undefined
            }
        >
            {children}
        </DndProvider>
    );
};

const usePublishElementState = (
    setProps: ((props: UnknownRecord) => void) | undefined,
    current: UnknownRecord,
    enabled = true
) => {
    const currentKey = enabled ? JSON.stringify(current) : "";
    const previousKeyRef = useRef(currentKey);
    useEffect(() => {
        if (currentKey === previousKeyRef.current) {
            return;
        }
        if (!enabled) return;
        previousKeyRef.current = currentKey;
        setProps?.(current);
    }, [current, currentKey, enabled, setProps]);
};

const elementStyle = (
    style: React.CSSProperties | undefined,
    disabled: boolean,
    active: boolean
): React.CSSProperties => ({
    cursor: disabled ? "not-allowed" : active ? "grabbing" : "grab",
    touchAction: "none",
    ...style,
});

const resolveSortableElement = (element: Element | null, selector?: string): Element | null => {
    if (!element || !selector) {
        return element;
    }
    try {
        return element.closest(selector) ?? element;
    } catch (error) {
        console.warn(`Invalid Sortable elementSelector: ${selector}`, error);
        return element;
    }
};

/** Draggable runtime implementation. */
export const Draggable = ({
    publishState = true,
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
    usePublishElementState(setProps, { isDragging, isDropping, isDragSource }, publishState);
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
            "data-dash-is-loading": getLoadingState(loading_state) || undefined,
            ...(tag === "button" ? { type: "button" } : {}),
        },
        children
    );
};

/** Droppable runtime implementation. */
export const Droppable = ({
    publishState = true,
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
    void previousDropTarget;
    const { ref, isDropTarget } = useDroppable({
        id: dropId,
        data,
        type,
        accept,
        collisionPriority,
        disabled,
    });
    usePublishElementState(setProps, { isDropTarget }, publishState);
    return React.createElement(
        tag,
        {
            ...htmlProps,
            ref,
            className,
            style,
            "data-dnd-droppable": dropId,
            "data-dnd-state": isDropTarget ? "over" : "idle",
            "data-dash-is-loading": getLoadingState(loading_state) || undefined,
            ...(tag === "button" ? { type: "button" } : {}),
        },
        children
    );
};

/** Sortable runtime implementation. */
export const Sortable = ({
    publishState = true,
    feedback,
    dropAnimation,
    sortableId,
    index,
    elementSelector,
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
    void previousDragging;
    void previousDropping;
    void previousDragSource;
    void previousDropTarget;
    const hasHandle = handle !== undefined && handle !== null;
    const child =
        asChild && React.isValidElement<React.HTMLAttributes<Element> & React.RefAttributes<Element>>(children)
            ? children
            : null;
    const cloneChild =
        child && (!hasHandle || (typeof child.type === "string" && HANDLE_CHILD_TAGS.has(child.type))) ? child : null;
    const requiresWrapper = Boolean(child && !cloneChild);
    const selfHandle = hasHandle && (cloneChild ? cloneChild.type === "button" : tag === "button");
    const [renderedElement, setRenderedElement] = useState<Element | null>(null);
    const [element, setElement] = useState<Element | null>(null);
    useEffect(() => {
        if (element?.tagName !== "TR" || element.hasAttribute("data-dac-sortable-table-row")) return;
        element.setAttribute("data-dac-sortable-table-row", "");
        return () => element.removeAttribute("data-dac-sortable-table-row");
    }, [element]);
    const plugins = useMemo<NonNullable<Parameters<typeof useSortable>[0]["plugins"]>>(() => {
        const tableElement = element?.tagName === "TR" || element?.tagName === "TH";
        const mode = feedback ?? (element?.tagName === "TH" ? "move" : "default");
        return (defaults) => [
            ...defaults,
            Feedback.configure({
                feedback: mode,
                dropAnimation: dropAnimation === undefined && tableElement ? null : dropAnimation,
            }),
        ];
    }, [dropAnimation, element, feedback]);
    const {
        ref: sortableRef,
        handleRef: sortableHandleRef,
        isDragging,
        isDropping,
        isDragSource,
        isDropTarget,
    } = useSortable({
        id: sortableId,
        index,
        data,
        type,
        group,
        accept,
        collisionPriority,
        disabled,
        transition,
        alignment,
        plugins,
    });
    const fullyDisabled = disabled === true || (typeof disabled === "object" && disabled.draggable === true);
    const sortableStyle = elementStyle(style, fullyDisabled, isDragging);
    if (hasHandle && !selfHandle && style?.touchAction === undefined) {
        sortableStyle.touchAction = undefined;
    }
    if (isDragging) {
        sortableStyle.position = "relative";
        sortableStyle.zIndex = 1;
    }
    if (hasHandle && !selfHandle && style?.cursor === undefined) {
        sortableStyle.cursor = "default";
    }
    usePublishElementState(setProps, { isDragging, isDropping, isDragSource, isDropTarget }, publishState);
    useEffect(() => {
        if (requiresWrapper) {
            console.warn(
                "Sortable asChild with a handle requires a supported native container; rendering a wrapper instead."
            );
        }
    }, [requiresWrapper]);
    const setSortableElement = useCallback(
        (node: Element | null) => {
            if (selfHandle) {
                sortableHandleRef(node instanceof HTMLButtonElement ? node : null);
            }
            const sortableElement = resolveSortableElement(node, elementSelector);
            sortableRef(sortableElement);
            setRenderedElement(node);
            setElement(sortableElement);
        },
        [elementSelector, selfHandle, sortableHandleRef, sortableRef]
    );
    useEffect(() => {
        if (!(element instanceof HTMLElement) || element === renderedElement) {
            return;
        }
        const previousCursor = element.style.cursor;
        const previousTouchAction = element.style.touchAction;
        if (!hasHandle) {
            element.style.cursor = fullyDisabled ? "not-allowed" : isDragging ? "grabbing" : "move";
            element.style.touchAction = "none";
        }
        return () => {
            element.style.cursor = previousCursor;
            element.style.touchAction = previousTouchAction;
        };
    }, [element, fullyDisabled, hasHandle, isDragging, renderedElement]);
    const childRef = child
        ? ((Number.parseInt(React.version, 10) >= 19
              ? (child.props as { ref?: React.Ref<Element> }).ref
              : (child as unknown as { ref?: React.Ref<Element> }).ref) ?? null)
        : null;
    const childRefCleanup = useRef<(() => void) | null>(null);
    const composedRef = useCallback(
        (node: Element | null) => {
            setSortableElement(node);
            if (node === null && childRefCleanup.current) {
                childRefCleanup.current();
                childRefCleanup.current = null;
            } else if (typeof childRef === "function") {
                const cleanup: unknown = childRef(node);
                if (typeof cleanup === "function") childRefCleanup.current = cleanup as () => void;
            } else if (childRef) (childRef as React.MutableRefObject<Element | null>).current = node;
        },
        [childRef, setSortableElement]
    );
    const elementProps = {
        ...htmlProps,
        ref: composedRef,
        className,
        style: sortableStyle,
        tabIndex: hasHandle || fullyDisabled ? tabIndex : (tabIndex ?? 0),
        "data-dnd-sortable": sortableId,
        "data-dnd-index": index,
        "data-dnd-state": isDropping ? "dropping" : isDragging ? "dragging" : isDropTarget ? "over" : "idle",
        "data-dash-is-loading": getLoadingState(loading_state) || undefined,
        ...(selfHandle
            ? {
                  "aria-label": handleAriaLabel,
                  "data-dnd-handle": sortableId,
                  disabled: fullyDisabled,
              }
            : {}),
    };
    const handleButton =
        hasHandle && !selfHandle ? (
            <button
                ref={sortableHandleRef}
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
        ) : null;
    if (cloneChild) {
        const childProps = cloneChild.props as {
            className?: string;
            style?: React.CSSProperties;
            tabIndex?: number;
            children?: React.ReactNode;
            disabled?: boolean;
            "aria-label"?: string;
        };
        return React.cloneElement(
            cloneChild,
            {
                ...elementProps,
                ...(selfHandle
                    ? {
                          disabled: fullyDisabled || childProps.disabled,
                          "aria-label": childProps["aria-label"] ?? handleAriaLabel,
                      }
                    : {}),
                className:
                    [childProps.className, className, ...(selfHandle ? [handleClassName] : [])]
                        .filter(Boolean)
                        .join(" ") || undefined,
                style: {
                    ...childProps.style,
                    ...sortableStyle,
                    ...(selfHandle ? handleStyle : {}),
                },
                tabIndex: fullyDisabled ? childProps.tabIndex : (childProps.tabIndex ?? tabIndex ?? 0),
            },
            hasHandle ? (
                <>
                    {childProps.children}
                    {selfHandle ? handle : handleButton}
                </>
            ) : (
                childProps.children
            )
        );
    }
    return React.createElement(
        tag,
        {
            ...elementProps,
            className: [className, ...(selfHandle ? [handleClassName] : [])].filter(Boolean).join(" ") || undefined,
            style: { ...sortableStyle, ...(selfHandle ? handleStyle : {}) },
            ...(tag === "button" ? { type: "button" } : {}),
        },
        hasHandle ? (
            <>
                {children}
                {selfHandle ? handle : handleButton}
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
    setProps,
    loading_state,
    ...htmlProps
}: DragOverlayProps) => {
    void setProps;
    const rootProps = useRef(htmlProps);
    rootProps.current = {
        ...htmlProps,
        "data-dash-is-loading": getLoadingState(loading_state) || undefined,
    } as typeof htmlProps;
    // Upstream forwards only visual props, so adapt its tag without introducing another DOM node.
    const Root = useMemo(
        () =>
            React.forwardRef<HTMLElement, React.HTMLAttributes<HTMLElement>>(
                function DragOverlayRoot(overlayProps, ref) {
                    return React.createElement(tag, { ...rootProps.current, ...overlayProps, ref });
                }
            ),
        [tag]
    );
    return (
        <DndOverlay
            tag={Root as unknown as string}
            disabled={disabled}
            dropAnimation={dropAnimation}
            className={className}
            style={style}
        >
            {children}
        </DndOverlay>
    );
};
