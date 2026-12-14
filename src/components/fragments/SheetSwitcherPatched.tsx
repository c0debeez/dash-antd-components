import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { ReloadOutlined, SwapOutlined } from "@ant-design/icons";
import { DragDropProvider, type DragEndEvent, type DragStartEvent, useDroppable } from "@dnd-kit/react";
import { useSortable } from "@dnd-kit/react/sortable";
import { Button, Checkbox, Popover } from "antd";
import isEqual from "lodash/isEqual";
import React from "react";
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

type SwitcherText = "expand" | "title" | "reset" | "cancel" | "submit";

const getSwitcherText = (locale: string | undefined, text: SwitcherText) => {
    const english = locale?.toLowerCase().startsWith("en");
    const values: Record<SwitcherText, [string, string]> = {
        expand: ["展开子项", "Expand children"],
        title: ["行列切换", "Switch rows and columns"],
        reset: ["恢复默认", "Reset"],
        cancel: ["取消", "Cancel"],
        submit: ["确定", "OK"],
    };
    return values[text][english ? 1 : 0];
};

type PatchedDimensionItemProps = DimensionCommonProps & {
    index: number;
    item: SwitcherItem;
    droppableType: string;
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
        droppableType,
        draggingItemId,
        onVisibleItemChange,
        dragPortalStyle,
    }: PatchedDimensionItemProps) => {
        const [element, setElement] = React.useState<Element | null>(null);
        const { isDragging } = useSortable({
            id,
            index,
            group: fieldType,
            type: droppableType,
            accept: droppableType,
            data: { fieldType },
            disabled: isDragDisabled,
            element,
        });
        return (
            <div
                ref={setElement}
                style={isDragging ? dragPortalStyle : undefined}
                className={cx(getSwitcherClassName(selectable ? "checkable-list" : "normal-list"), {
                    dragging: isDragging,
                    "disable-dragging": isDragDisabled,
                })}
            >
                <SingleItem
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
    }
);
PatchedDimensionItem.displayName = "PatchedDimensionItem";

type PatchedDimensionProps = SwitcherField &
    DimensionCommonProps & {
        droppableType: string;
        text: string;
        icon: React.FunctionComponent;
        locale?: string;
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
        expandText,
        locale,
        allowEmpty = true,
        items = [],
        droppableType,
        text,
        icon: Icon,
        dragPortalStyle,
        ...commonProps
    } = props;
    const [expandChildren, setExpandChildren] = React.useState(true);
    const [dropElement, setDropElement] = React.useState<Element | null>(null);
    const { isDropTarget } = useDroppable({
        id: `s2-switcher-${fieldType}`,
        type: droppableType,
        accept: droppableType,
        // Prefer individual sortable items when the pointer overlaps the group.
        collisionPriority: -1,
        data: { fieldType },
        element: dropElement,
    });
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
                            {expandText ?? getSwitcherText(locale, "expand")}
                        </Checkbox>
                    </div>
                )}
            </div>
            <div
                ref={setDropElement}
                className={cx(getSwitcherClassName("dimension", "items"), {
                    [getSwitcherClassName("dimension", "items-highlight")]: isDropTarget,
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
                        droppableType={droppableType}
                        dragPortalStyle={dragPortalStyle}
                        expandable={expandable}
                        expandChildren={expandChildren}
                        selectable={selectable}
                        isDragDisabled={isDragDisabled}
                    />
                ))}
            </div>
        </div>
    );
});
PatchedDimension.displayName = "PatchedDimension";

type PatchedContentProps = Omit<SwitcherProps, "title" | "icon" | "popover" | "disabled" | "children"> & {
    onToggleVisible: () => void;
    locale?: string;
    dragPortalStyle?: React.CSSProperties;
};

const PatchedContent = ({
    innerContentClassName,
    contentTitleText,
    resetText,
    locale,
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

    const onDragStart = (event: DragStartEvent) => {
        setDraggingItemId(event.operation.source ? String(event.operation.source.id) : null);
    };

    const onDragEnd = (event: DragEndEvent) => {
        setDraggingItemId(null);
        if (event.canceled) return;
        const source = event.operation.source as {
            index?: number;
            initialIndex?: number;
            group?: string;
            initialGroup?: string;
        } | null;
        const target = event.operation.target as {
            index?: number;
            group?: string;
            data?: { fieldType?: string };
        } | null;
        const sourceType = (source?.initialGroup ?? source?.group) as FieldType | undefined;
        const targetType = (target?.group ?? target?.data?.fieldType) as FieldType | undefined;
        const sourceIndex = source?.initialIndex ?? source?.index;
        if (!sourceType || !targetType || sourceIndex === undefined) return;
        if (switcherConfig[sourceType].droppableType !== switcherConfig[targetType].droppableType) return;

        setState((current) => {
            const sourceItems = [...(current[sourceType] ?? [])];
            const targetItems = sourceType === targetType ? sourceItems : [...(current[targetType] ?? [])];
            const [moved] = sourceItems.splice(sourceIndex, 1);
            if (!moved) return current;
            const targetIndex = Math.min(target?.index ?? targetItems.length, targetItems.length);
            targetItems.splice(targetIndex, 0, moved);
            return {
                ...current,
                [sourceType]: sourceItems,
                [targetType]: targetItems,
            };
        });
    };

    return (
        <DragDropProvider onDragStart={onDragStart} onDragEnd={onDragEnd}>
            <div className={cx(innerContentClassName, getSwitcherClassName("content"))}>
                <header className={getSwitcherClassName("content", "header")}>
                    {contentTitleText ?? getSwitcherText(locale, "title")}
                </header>
                <main className={cx(getSwitcherClassName("content", "main"), getMainLayoutClassName(sheetType))}>
                    {SWITCHER_FIELDS.filter((field) => sheetType !== "table" || field === FieldType.Cols).map(
                        (field) => (
                            <PatchedDimension
                                {...defaultFields[field]}
                                {...switcherConfig[field]}
                                locale={locale}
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
                        {resetText ?? getSwitcherText(locale, "reset")}
                    </Button>
                    <div className={getSwitcherClassName("content", "footer", "actions")}>
                        <Button className="action-button" onClick={onToggleVisible}>
                            {getSwitcherText(locale, "cancel")}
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
                            {getSwitcherText(locale, "submit")}
                        </Button>
                    </div>
                </footer>
            </div>
        </DragDropProvider>
    );
};

type SheetSwitcherPatchedProps = SwitcherProps & { dragPortalStyle?: React.CSSProperties; locale?: string };

export const SheetSwitcherPatched = ({
    title,
    icon,
    popover,
    disabled,
    children,
    dragPortalStyle,
    locale,
    ...contentProps
}: SheetSwitcherPatchedProps) => {
    const { rows, columns, values, sheetType } = contentProps;
    const revision = useDeepCompareSignal({ rows, columns, values, sheetType });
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
                    key={revision}
                    {...contentProps}
                    locale={locale}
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
                    {title || getSwitcherText(locale, "title")}
                </Button>
            )}
        </Popover>
    );
};
