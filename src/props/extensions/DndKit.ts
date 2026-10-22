import React from "react";
import type { DashBaseProps, DashStyle } from "props/shared/dash";

export type DndIdentifier = string | number;
export type DndEntityType = string | number;
export type DndData = Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
export type DndTag = "div" | "span" | "button" | "li" | "section" | "article";
export type DndEventType = "beforeDragStart" | "collision" | "dragStart" | "dragMove" | "dragOver" | "dragEnd";
export interface DndFeedbackProps {
    /** Visual feedback mode. Omit to select the default for the resolved HTML element. */
    feedback?: "default" | "move" | "clone" | "none";
    /** Drop animation timing, or null to finish immediately. Separate from the sortable transition. */
    dropAnimation?: {
        /** Animation duration in milliseconds. */
        duration?: number;
        /** CSS easing function. */
        easing?: string;
    } | null;
}

export interface DndCoordinates {
    /** Horizontal coordinate. */
    x: number;
    /** Vertical coordinate. */
    y: number;
}

export interface DndPosition {
    /** Initial pointer position. */
    initial: DndCoordinates;
    /** Current pointer position. */
    current: DndCoordinates;
    /** Previous pointer position, when available. */
    previous?: DndCoordinates | null;
    /** Delta from the initial position. */
    delta: DndCoordinates;
}

export interface DndEntitySnapshot {
    /** Entity identifier. */
    id: DndIdentifier;
    /** Optional entity type. */
    type?: DndEntityType | null;
    /** JSON-safe entity data. */
    data?: DndData | null;
    /** Current sortable index. */
    index?: number | null;
    /** Sortable index when dragging started. */
    initialIndex?: number | null;
    /** Current sortable group. */
    group?: DndIdentifier | null;
    /** Sortable group when dragging started. */
    initialGroup?: DndIdentifier | null;
}

export interface DndCollisionSnapshot {
    /** Droppable identifier. */
    id: DndIdentifier;
    /** Collision priority. */
    priority: number;
    /** Collision detector type. */
    type: number;
    /** Collision score. */
    value: number;
    /** JSON-safe collision data. */
    data?: DndData | null;
}

export interface DndEventSnapshot {
    /** Drag lifecycle event type. */
    type: DndEventType;
    /** Source draggable. */
    source?: DndEntitySnapshot | null;
    /** Current drop target. */
    target?: DndEntitySnapshot | null;
    /** Whether the operation was cancelled. */
    canceled: boolean;
    /** Current operation status. */
    status?: string | null;
    /** Pointer position history. */
    position?: DndPosition | null;
    /** Current transform. */
    transform?: DndCoordinates | null;
    /** Absolute movement coordinates supplied by a drag-move event. */
    to?: DndCoordinates | null;
    /** Relative movement coordinates supplied by a drag-move event. */
    by?: DndCoordinates | null;
    /** Collision summaries supplied by a collision event. */
    collisions?: DndCollisionSnapshot[];
    /** Event timestamp in milliseconds. */
    timestamp: number;
}

export interface DragDropProviderProps extends DashBaseProps {
    /** Components that participate in this drag-and-drop context. */
    children?: React.ReactNode;
    /**
     * Events published to dragEvent: beforeDragStart, collision, dragStart,
     * dragMove, dragOver, or dragEnd. Defaults to dragEnd only. Supplying a
     * list replaces that default; use [] to disable event publication.
     */
    eventTypes?: DndEventType[];
    /** Publish activeId, overId and status to Dash. Defaults to true; false does not disable dragEvent. */
    publishState?: boolean;
    /** Minimum interval between dragMove updates in milliseconds. Defaults to 50; the first update is immediate. Set to 0 to publish every move. */
    dragMoveThrottle?: number;
    /**
     * Pointer movement in pixels required before dragging starts. When
     * omitted, DndKit's default pointer activation constraints are used.
     */
    pointerActivationDistance?: number;
    /** Restrict pointer dragging to one axis. Omit for unrestricted movement. */
    axis?: "horizontal" | "vertical";
    /** CSS selector matched against the dragged element's nearest ancestor. Dragging stays inside that ancestor; no match leaves movement unrestricted. */
    boundarySelector?: string;
    /** Latest JSON-safe event selected by eventTypes. */
    dragEvent?: DndEventSnapshot | null;
    /** Identifier of the active draggable, or null while idle. */
    activeId?: DndIdentifier | null;
    /** Identifier of the current drop target, or null when there is no target. */
    overId?: DndIdentifier | null;
    /** Current provider status. */
    status?: "idle" | "initializing" | "dragging";
}

export interface DndElementProps extends DashBaseProps {
    /** Publish this element's drag/drop state flags to Dash. Defaults to true; local visual feedback is unaffected. */
    publishState?: boolean;
    /** Component content. */
    children?: React.ReactNode;
    /** HTML element rendered by the wrapper. Defaults to div. */
    tag?: DndTag;
    /** JSON-safe data attached to the drag-and-drop entity. */
    data?: DndData;
    /** Entity type used by droppable accept rules. */
    type?: DndEntityType;
    /** Whether interaction is disabled. Defaults to false. */
    disabled?: boolean;
}

export interface DraggableProps extends DndElementProps {
    /** Identifier unique within the nearest DragDropProvider. */
    dragId: DndIdentifier;
    /** Horizontal and vertical overlay alignment. */
    alignment?: {
        /** Horizontal alignment. */
        x: "start" | "center" | "end";
        /** Vertical alignment. */
        y: "start" | "center" | "end";
    };
    /** Whether this entity is currently being dragged. */
    isDragging?: boolean;
    /** Whether this entity is currently playing its drop animation. */
    isDropping?: boolean;
    /** Whether this entity is the active drag source. */
    isDragSource?: boolean;
}

export interface DroppableProps extends DndElementProps {
    /** Identifier unique within the nearest DragDropProvider. */
    dropId: DndIdentifier;
    /** Draggable types accepted by this target. */
    accept?: string | number | Array<string | number>;
    /** Collision priority. Higher values win when targets overlap. */
    collisionPriority?: number;
    /** Whether this entity is the current drop target. */
    isDropTarget?: boolean;
}

export interface SortableProps extends Omit<DndElementProps, "disabled">, DndFeedbackProps {
    /** Identifier unique within the nearest DragDropProvider. */
    sortableId: DndIdentifier;
    /** Current zero-based index within the sortable group. */
    index: number;
    /** CSS selector for an ancestor to move instead of the rendered element, such as tr or .ant-listy-item. Falls back to the rendered element when unmatched. */
    elementSelector?: string;
    /**
     * Clone the single React child and attach sortable behavior directly to
     * it instead of rendering a wrapper element. With a handle, the child
     * must be a native button, div, span, li, section, or article; other
     * children use a wrapper. Defaults to false.
     */
    asChild?: boolean;
    /**
     * Content rendered inside a dedicated drag handle button. When omitted,
     * the entire sortable element starts dragging.
     */
    handle?: React.ReactNode;
    /** Accessible label for the generated drag handle button. Defaults to "Drag item". */
    handleAriaLabel?: string;
    /** CSS class applied to the generated drag handle button. */
    handleClassName?: string;
    /** Inline style applied to the generated drag handle button. */
    handleStyle?: DashStyle;
    /** Optional sortable group identifier. */
    group?: DndIdentifier;
    /** Draggable types accepted by this sortable target. */
    accept?: string | number | Array<string | number>;
    /** Disable both roles, or disable dragging and dropping independently. Defaults to false. */
    disabled?:
        | boolean
        | {
              /** Disable the draggable role. */
              draggable?: boolean;
              /** Disable the droppable role. */
              droppable?: boolean;
          };
    /** Collision priority. Higher values win when targets overlap. */
    collisionPriority?: number;
    /** Sort animation configuration, or null to disable transitions. */
    transition?: {
        /** Transition duration in milliseconds. */
        duration?: number;
        /** CSS easing function. */
        easing?: string;
        /** Animate index changes while no drag operation is active. */
        idle?: boolean;
    } | null;
    /** Horizontal and vertical overlay alignment. */
    alignment?: {
        /** Horizontal alignment. */
        x: "start" | "center" | "end";
        /** Vertical alignment. */
        y: "start" | "center" | "end";
    };
    /** Whether this entity is currently being dragged. */
    isDragging?: boolean;
    /** Whether this entity is currently playing its drop animation. */
    isDropping?: boolean;
    /** Whether this entity is the active drag source. */
    isDragSource?: boolean;
    /** Whether this entity is the current drop target. */
    isDropTarget?: boolean;
}

export interface DragOverlayProps extends DashBaseProps {
    /** Overlay content rendered only while a drag operation is active. */
    children?: React.ReactNode;
    /** HTML element rendered for the overlay. Defaults to div. */
    tag?: DndTag;
    /** Whether the overlay is disabled. Defaults to false. */
    disabled?: boolean;
    /** Drop animation configuration, or null to disable the animation. */
    dropAnimation?: {
        /** Animation duration in milliseconds. */
        duration?: number;
        /** CSS easing function. */
        easing?: string;
    } | null;
    /** CSS style applied to the overlay element. */
    style?: DashStyle;
}
