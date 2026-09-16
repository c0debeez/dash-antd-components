import { ReloadOutlined, SwapOutlined } from "@ant-design/icons";
import { i18n } from "@antv/s2";
import { Button, Checkbox, Popover } from "antd";
import isEqual from "lodash/isEqual";
import React from "react";
import { createPortal } from "react-dom";
import {
    DragDropContext,
    Draggable,
    DraggableProvided,
    DraggableStateSnapshot,
    Droppable,
    DropResult,
} from "react-beautiful-dnd";
import { SingleItem } from "@antv/s2-react-components/esm/components/switcher/item/single-item";
import { FieldType, SWITCHER_FIELDS } from "@antv/s2-react-components/esm/components/switcher/constant";
import type {
    DimensionCommonProps,
    SwitcherField,
    SwitcherItem,
    SwitcherProps,
    SwitcherState,
} from "@antv/s2-react-components/esm/components/switcher/interface";
import {
    checkItem,
    generateSwitchResult,
    getMainLayoutClassName,
    getSwitcherClassName,
    getSwitcherConfig,
    getSwitcherState,
    moveItem,
    shouldCrossRows,
} from "@antv/s2-react-components/esm/components/switcher/util";

const cx = (...values: Array<string | undefined | false | Record<string, boolean>>) =>
    values
        .flatMap((value) =>
            typeof value === "string"
                ? [value]
                : value
                  ? Object.entries(value)
                        .filter(([, enabled]) => enabled)
                        .map(([name]) => name)
                  : []
        )
        .join(" ");

type PatchedDimensionItemProps = DimensionCommonProps & {
    index: number;
    item: SwitcherItem;
    expandChildren: boolean;
    isDragDisabled: boolean;
    dragPortalStyle?: React.CSSProperties;
};

const PatchedDimensionItem = React.memo(
    ({
        fieldType,
        item: { id, displayName, checked = true, children = [] },
        expandable,
        expandChildren,
        isDragDisabled,
        selectable,
        index,
        draggingItemId,
        onVisibleItemChange,
        dragPortalStyle,
    }: PatchedDimensionItemProps) => (
        <Draggable draggableId={id} index={index} isDragDisabled={isDragDisabled}>
            {(provided: DraggableProvided, snapshot: DraggableStateSnapshot) => {
                const item = (
                    <div
                        {...provided.draggableProps}
                        ref={provided.innerRef}
                        style={{ ...provided.draggableProps.style, ...dragPortalStyle }}
                        className={cx(getSwitcherClassName(selectable ? "checkable-list" : "normal-list"), {
                            dragging: snapshot.isDragging,
                            "disable-dragging": isDragDisabled,
                        })}
                    >
                        <SingleItem
                            dragHandleProps={provided.dragHandleProps}
                            fieldType={fieldType}
                            id={id}
                            displayName={displayName}
                            checked={checked}
                            onVisibleItemChange={onVisibleItemChange}
                            selectable={selectable}
                            className={cx(selectable ? "checkable-item" : "normal-item", {
                                "item-collapse": !expandChildren,
                            })}
                        />
                        {expandable && expandChildren && children.length > 0 && draggingItemId !== id && (
                            <div className="child-items">
                                {children.map((child) => (
                                    <SingleItem
                                        key={child.id}
                                        id={child.id}
                                        fieldType={fieldType}
                                        displayName={child.displayName}
                                        disabled={!checked}
                                        checked={child.checked}
                                        parentId={id}
                                        selectable={selectable}
                                        onVisibleItemChange={onVisibleItemChange}
                                        className="checkable-item"
                                    />
                                ))}
                            </div>
                        )}
                    </div>
                );

                // RBD uses position:fixed while dragging. Portaling the item out of the
                // transformed Popover prevents its viewport coordinates being offset twice.
                return snapshot.isDragging && typeof document !== "undefined"
                    ? createPortal(item, document.body)
                    : item;
            }}
        </Draggable>
    )
);
PatchedDimensionItem.displayName = "PatchedDimensionItem";

type PatchedDimensionProps = SwitcherField &
    DimensionCommonProps & {
        droppableType: string;
        text: string;
        icon: React.FunctionComponent;
        crossRows?: boolean;
        dragPortalStyle?: React.CSSProperties;
    };

const useAfterAnimationFrame = () => {
    const [enabled, setEnabled] = React.useState(false);
    React.useEffect(() => {
        const frame = requestAnimationFrame(() => setEnabled(true));
        return () => cancelAnimationFrame(frame);
    }, []);
    return enabled;
};

const PatchedDimension = React.memo((props: PatchedDimensionProps) => {
    const {
        fieldType,
        crossRows = false,
        selectable = false,
        expandable = false,
        expandText = i18n("展开子项"),
        allowEmpty = true,
        items = [],
        droppableType,
        text,
        icon: Icon,
        ...commonProps
    } = props;
    const [expandChildren, setExpandChildren] = React.useState(true);
    const enabled = useAfterAnimationFrame();
    if (!enabled) return null;

    const isDragDisabled = !allowEmpty && items.length === 1;
    return (
        <div className={cx(getSwitcherClassName("dimension"), { "long-dimension": crossRows })}>
            <div className={getSwitcherClassName("dimension", "header")}>
                <div className="title">
                    <Icon /> <span>{text}</span>
                </div>
                {expandable && (
                    <div className="expand-option">
                        <Checkbox
                            checked={expandChildren}
                            onChange={(event) => setExpandChildren(event.target.checked)}
                        >
                            {expandText}
                        </Checkbox>
                    </div>
                )}
            </div>
            <Droppable droppableId={fieldType} type={droppableType}>
                {(provided, snapshot) => (
                    <div
                        ref={provided.innerRef}
                        {...provided.droppableProps}
                        className={cx(getSwitcherClassName("dimension", "items"), {
                            [getSwitcherClassName("dimension", "items-highlight")]: snapshot.isDraggingOver,
                            [getSwitcherClassName("dimension", "long-items")]: crossRows,
                        })}
                    >
                        {items.map((item, index) => (
                            <PatchedDimensionItem
                                {...commonProps}
                                key={item.id}
                                index={index}
                                fieldType={fieldType}
                                item={item}
                                expandable={expandable}
                                expandChildren={expandChildren}
                                selectable={selectable}
                                isDragDisabled={isDragDisabled}
                            />
                        ))}
                        {provided.placeholder}
                    </div>
                )}
            </Droppable>
        </div>
    );
});
PatchedDimension.displayName = "PatchedDimension";

type PatchedContentProps = Omit<SwitcherProps, "title" | "icon" | "popover" | "disabled" | "children"> & {
    onToggleVisible: () => void;
    dragPortalStyle?: React.CSSProperties;
};

const PatchedContent = ({
    innerContentClassName,
    contentTitleText = i18n("行列切换"),
    resetText = i18n("恢复默认"),
    allowExchangeHeader = true,
    onToggleVisible,
    onSubmit,
    sheetType = "pivot",
    dragPortalStyle,
    ...defaultFields
}: PatchedContentProps) => {
    const defaultState = getSwitcherState(defaultFields);
    const [state, setState] = React.useState<SwitcherState>(defaultState);
    const [draggingItemId, setDraggingItemId] = React.useState<string | null>(null);
    const switcherConfig = getSwitcherConfig(allowExchangeHeader);

    const onDragEnd = ({ destination, source }: DropResult) => {
        setDraggingItemId(null);
        if (!destination || (destination.droppableId === source.droppableId && destination.index === source.index))
            return;
        setState((current) => ({
            ...current,
            ...moveItem(
                current[source.droppableId as FieldType],
                current[destination.droppableId as FieldType],
                source,
                destination
            ),
        }));
    };

    return (
        <DragDropContext onBeforeCapture={({ draggableId }) => setDraggingItemId(draggableId)} onDragEnd={onDragEnd}>
            <div className={cx(innerContentClassName, getSwitcherClassName("content"))}>
                <header className={getSwitcherClassName("content", "header")}>{contentTitleText}</header>
                <main className={cx(getSwitcherClassName("content", "main"), getMainLayoutClassName(sheetType))}>
                    {SWITCHER_FIELDS.filter((field) => sheetType !== "table" || field === FieldType.Cols).map(
                        (field) => (
                            <PatchedDimension
                                {...defaultFields[field]}
                                {...switcherConfig[field]}
                                key={field}
                                fieldType={field}
                                items={state[field]}
                                crossRows={shouldCrossRows(sheetType, field)}
                                draggingItemId={draggingItemId}
                                dragPortalStyle={dragPortalStyle}
                                onVisibleItemChange={(type, checked, id, parentId) =>
                                    setState((current) => ({
                                        ...current,
                                        [type]: checkItem(current[type], checked, id, parentId),
                                    }))
                                }
                            />
                        )
                    )}
                </main>
                <footer className={getSwitcherClassName("content", "footer")}>
                    <Button
                        type="text"
                        icon={<ReloadOutlined />}
                        className={getSwitcherClassName("content", "footer", "reset-button")}
                        disabled={isEqual(defaultState, state)}
                        onClick={() => setState(defaultState)}
                    >
                        {resetText}
                    </Button>
                    <div className={getSwitcherClassName("content", "footer", "actions")}>
                        <Button className="action-button" onClick={onToggleVisible}>
                            {i18n("取消")}
                        </Button>
                        <Button
                            className="action-button"
                            type="primary"
                            disabled={isEqual(defaultState, state)}
                            onClick={() => {
                                onToggleVisible();
                                onSubmit?.(generateSwitchResult(state));
                            }}
                        >
                            {i18n("确定")}
                        </Button>
                    </div>
                </footer>
            </div>
        </DragDropContext>
    );
};

type S2SwitcherPatchedProps = SwitcherProps & { dragPortalStyle?: React.CSSProperties };

export const S2SwitcherPatched = ({
    title,
    icon,
    popover,
    disabled,
    children,
    dragPortalStyle,
    ...contentProps
}: S2SwitcherPatchedProps) => {
    const [open, setOpen] = React.useState(false);
    return (
        <Popover
            trigger="click"
            placement="bottomLeft"
            destroyOnHidden
            {...popover}
            open={!disabled && open}
            onOpenChange={(nextOpen) => setOpen(nextOpen)}
            content={
                <PatchedContent
                    {...contentProps}
                    dragPortalStyle={dragPortalStyle}
                    onToggleVisible={() => setOpen(false)}
                />
            }
        >
            {children || (
                <Button
                    className={getSwitcherClassName("entry-button")}
                    size="small"
                    disabled={disabled}
                    icon={icon || <SwapOutlined rotate={90} />}
                >
                    {title || i18n("行列切换")}
                </Button>
            )}
        </Popover>
    );
};
