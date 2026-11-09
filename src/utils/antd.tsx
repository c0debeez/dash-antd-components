import React, { useCallback, useEffect, useRef, useState } from "react";
import ConfigProvider from "antd/es/config-provider";
import type { Locale } from "antd/es/locale";
import { DashBaseProps } from "props/shared/dash";
import { getLoadingState, newRenderDashComponent, renderDashComponent } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";
import { NavigationLink } from "utils/links";
import { DEFAULT_ANTD_LOCALE, useAntdLocale } from "utils/locales";
import { omit } from "utils/object";

export { normalizeAntdLocale, useAntdLocale } from "utils/locales";

export type AntdOption = Record<string, unknown>;

const DASH_ONLY_PROPS = [
    "key",
    "setProps",
    "loading_state",
    "componentPath",
    "_dashprivate_layout",
    "persistence",
    "persisted_props",
    "persistence_type",
    "debounce",
    "notificationKey",
    "breakpointBroken",
    "collapseType",
    "sizes",
    "draggerDoubleClickIndex",
    "activeLink",
    "clickedLink",
    "clickedKey",
    "editAction",
    "editedKey",
    "values",
    "errorFields",
    "previous",
    "selectSource",
    "previewCurrent",
    "paginationInfo",
    "recommendPage",
    "expandedAll",
    "filters",
    "sorter",
    "currentDataSource",
    "selectedRowKeys",
    "selectedRows",
    "expandedRowKeys",
    "selectedNodes",
    "checkedNodes",
    "halfCheckedKeys",
    "eventKey",
    "eventType",
    "dropInfo",
    "affixed",
    "drawerSize",
    "confirmed",
    "operation",
    "render",
    "selectedOptions",
    "selectedOption",
    "selectedValue",
    "sourceSelectedKeys",
    "targetSelectedKeys",
    "searchValue",
    "searchSource",
    "searchDirection",
    "scrollDirection",
    "scrollPosition",
    "clickedChecked",
    "hoverValue",
    "stepValue",
    "stepInfo",
    "resizeInfo",
    "searchPrefix",
    "selectedPrefix",
    "selectedLabels",
    "selectedNode",
    "selectExtra",
    "changeExtra",
    "loadedNode",
    "changedFile",
    "changeEvent",
    "previewedFile",
    "downloadFile",
    "removedFile",
    "dropFiles",
    "inputValues",
    "visible",
    "changedForm",
    "changedFields",
    "finishedForm",
    "finishedValues",
    "screens",
    "activeBreakpoints",
    "token",
    "hashId",
    "completeValue",
    "editableText",
    "editing",
    "ellipsisExpanded",
    "ellipsisVisible",
];

export const cleanAntdProps = <T extends Record<string, unknown>>(props: T): Omit<T, keyof DashBaseProps> => {
    const counterProps = Object.keys(props).filter((name) => name.startsWith("n_"));
    return omit([...DASH_ONLY_PROPS, ...counterProps], props) as unknown as Omit<T, keyof DashBaseProps>;
};

/** Resolve named function references after removing Dash-only state props. */
export const resolveAntdProps = <T extends Record<string, unknown>>(props: T): Record<string, unknown> => {
    const resolved = resolveProp(cleanAntdProps(props), { props }) as Record<string, unknown>;
    const renderProps = [
        "appendDots",
        "actionsRender",
        "cellRender",
        "customPaging",
        "displayRender",
        "expandIcon",
        "footer",
        "formatter",
        "fullCellRender",
        "headerRender",
        "iconRender",
        "indicatorsRender",
        "itemRender",
        "labelRender",
        "maxTagPlaceholder",
        "optionRender",
        "panelRender",
        "popupRender",
        "renderExtraFooter",
        "renderItem",
        "showTotal",
        "statusRender",
        "tagRender",
        "titleRender",
        "valueRender",
    ];
    renderProps.forEach((key) => {
        if (!Object.prototype.hasOwnProperty.call(resolved, key)) return;
        resolved[key] = normalizeRenderProp(
            resolved[key],
            ["props", key],
            key === "renderExtraFooter" || key === "statusRender"
        );
    });
    return normalizeInputSlots(resolved);
};

/** Normalize input adornments without dropping omitted ConfigProvider defaults. */
export const normalizeInputSlots = (
    props: Record<string, unknown>,
    path: unknown[] = ["props"]
): Record<string, unknown> => {
    const normalized = { ...props };
    for (const key of ["suffix", "suffixIcon", "clearIcon"] as const) {
        if (!Object.prototype.hasOwnProperty.call(props, key)) continue;
        const value = props[key];
        normalized[key] =
            typeof value === "function"
                ? normalizeRenderProp(value, [...path, key])
                : renderDashSlotAtPath(value as React.ReactNode, [...path, key]);
    }
    if (isPlainObject(props.allowClear) && "clearIcon" in props.allowClear) {
        normalized.allowClear = {
            ...props.allowClear,
            clearIcon: renderDashSlotAtPath(props.allowClear.clearIcon as React.ReactNode, [
                ...path,
                "allowClear",
                "clearIcon",
            ]),
        };
    }
    return normalized;
};

/** Keep custom picker footer/panel factories on the named-function boundary. */
export const normalizePickerComponents = (components: unknown, componentPath: unknown[]): unknown => {
    if (!components || typeof components !== "object") return components;
    return Object.fromEntries(
        Object.entries(components).map(([key, renderer]) => [
            key,
            typeof renderer === "function"
                ? normalizeRenderProp(renderer, [...componentPath, "props", "components", key])
                : renderer,
        ])
    );
};

/** Resolve a render callback result, optionally treating a fixed ReactNode as a constant renderer. */
export const normalizeRenderProp = (renderer: unknown, path: unknown[], allowStaticNode = false): unknown => {
    if (typeof renderer === "function") {
        return (...args: unknown[]) => renderDashSlotAtPath(renderer(...args) as React.ReactNode, path);
    }
    if (allowStaticNode && renderer !== undefined && renderer !== null) {
        return () => renderDashSlotAtPath(renderer as React.ReactNode, path);
    }
    return renderer;
};

/** Convert event payloads to bounded JSON-safe data before calling setProps. */
export const sanitizeForDash = (value: unknown, depth = 0, visited = new WeakSet<object>()): unknown => {
    if (value == null || typeof value === "string" || typeof value === "number" || typeof value === "boolean") {
        return value;
    }
    if (typeof value === "bigint") {
        return Number(value);
    }
    if (typeof value === "function" || typeof value === "symbol" || depth > 8) {
        return undefined;
    }
    if (value instanceof Date) {
        return value.toISOString();
    }
    if (Array.isArray(value)) {
        return value.map((item) => sanitizeForDash(item, depth + 1, visited)).filter((item) => item !== undefined);
    }
    if (typeof value !== "object") {
        return String(value);
    }
    if (visited.has(value)) {
        return undefined;
    }
    visited.add(value);
    const source = value as Record<string, unknown>;
    const result: Record<string, unknown> = {};
    Object.entries(source).forEach(([key, item]) => {
        if (
            key === "nativeEvent" ||
            key === "target" ||
            key === "currentTarget" ||
            key === "event" ||
            key === "node" ||
            key === "children" ||
            key === "parent"
        ) {
            return;
        }
        const normalized = sanitizeForDash(item, depth + 1, visited);
        if (normalized !== undefined) {
            result[key] = normalized;
        }
    });
    return result;
};

const getEventValue = (value: unknown): unknown => {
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

export const getAntdDashEventProps = (props: Record<string, unknown>): Record<string, unknown> => {
    const { setProps } = props as unknown as DashBaseProps;
    if (!setProps) {
        return {};
    }

    const eventProps: Record<string, unknown> = {};

    if ("value" in props) {
        eventProps.onChange = (value: unknown) => setProps({ value: getEventValue(value) });
    }
    if ("checked" in props) {
        eventProps.onChange = (value: unknown) => setProps({ checked: getEventValue(value) });
    }
    if ("open" in props) {
        eventProps.onOpenChange = (open: boolean) => setProps({ open });
    }
    if ("activeKey" in props) {
        eventProps.onChange = (activeKey: unknown) => setProps({ activeKey });
    }
    if ("current" in props) {
        eventProps.onChange = (current: unknown, pageSize?: unknown) =>
            setProps({ current, ...(pageSize === undefined ? {} : { pageSize }) });
    }
    if ("fileList" in props) {
        eventProps.onChange = (info: { fileList?: unknown[] }) => setProps({ fileList: info?.fileList || [] });
    }
    if ("selectedKeys" in props && !("targetKeys" in props)) {
        eventProps.onSelect = (selectedKeys: unknown) => setProps({ selectedKeys });
    }
    if ("checkedKeys" in props) {
        eventProps.onCheck = (checkedKeys: unknown) => setProps({ checkedKeys });
    }
    if ("expandedKeys" in props) {
        eventProps.onExpand = (expandedKeys: unknown) => setProps({ expandedKeys });
    }

    return eventProps;
};

const isDebounceDelay = (debounce: unknown): debounce is number => {
    return typeof debounce === "number" && Number.isFinite(debounce) && debounce > 0;
};

export const useAntdDashEventProps = (props: Record<string, unknown>): Record<string, unknown> => {
    const { setProps } = props as unknown as DashBaseProps;
    const debounce = props.debounce;
    const hasValue = Object.prototype.hasOwnProperty.call(props, "value");
    const [localValue, setLocalValue] = useState(props.value);
    const latestValueRef = useRef(props.value);
    const timerRef = useRef<number | null>(null);

    useEffect(() => {
        setLocalValue(props.value);
        latestValueRef.current = props.value;
    }, [props.value]);

    useEffect(() => {
        return () => {
            if (timerRef.current) {
                window.clearTimeout(timerRef.current);
            }
        };
    }, []);

    const nextCount = useCallback((name: string) => ((props[name] as number | undefined) || 0) + 1, [props]);

    const commitValue = useCallback(
        (value: unknown) => {
            if (!setProps) {
                return;
            }
            if (timerRef.current) {
                window.clearTimeout(timerRef.current);
                timerRef.current = null;
            }
            setProps({ value });
        },
        [setProps]
    );

    const scheduleValue = useCallback(
        (value: unknown) => {
            if (debounce === true) {
                return;
            }
            if (isDebounceDelay(debounce)) {
                if (timerRef.current) {
                    window.clearTimeout(timerRef.current);
                }
                timerRef.current = window.setTimeout(() => commitValue(value), debounce);
                return;
            }
            commitValue(value);
        },
        [commitValue, debounce]
    );

    if (!setProps) {
        return {};
    }

    const eventProps: Record<string, unknown> = {};

    if (hasValue) {
        eventProps.value = localValue;
        eventProps.onChange = (value: unknown, ...args: unknown[]) => {
            if (typeof props.onChange === "function") {
                props.onChange(value, ...args);
            }
            const nextValue = getEventValue(value);
            latestValueRef.current = nextValue;
            setLocalValue(nextValue);
            scheduleValue(nextValue);
        };
        if (debounce === true || "n_blur" in props) {
            eventProps.onBlur = () => {
                if (debounce === true) {
                    if (timerRef.current) {
                        window.clearTimeout(timerRef.current);
                        timerRef.current = null;
                    }
                    setProps({
                        value: latestValueRef.current,
                        n_blur: nextCount("n_blur"),
                    });
                    return;
                }
                setProps({ n_blur: nextCount("n_blur") });
            };
        }
        if (debounce === true || "n_submit" in props) {
            eventProps.onPressEnter = () => {
                if (debounce === true) {
                    if (timerRef.current) {
                        window.clearTimeout(timerRef.current);
                        timerRef.current = null;
                    }
                    setProps({
                        value: latestValueRef.current,
                        n_submit: nextCount("n_submit"),
                    });
                    return;
                }
                setProps({ n_submit: nextCount("n_submit") });
            };
        }
    }
    if ("checked" in props) {
        eventProps.onChange = (value: unknown, ...args: unknown[]) => {
            if (typeof props.onChange === "function") {
                props.onChange(value, ...args);
            }
            setProps({ checked: getEventValue(value) });
        };
    }
    if ("open" in props) {
        eventProps.onOpenChange = (open: boolean) => setProps({ open });
    }
    if ("activeKey" in props) {
        eventProps.onChange = (activeKey: unknown) => setProps({ activeKey });
    }
    if ("current" in props) {
        eventProps.onChange = (current: unknown, pageSize?: unknown) =>
            setProps({ current, ...(pageSize === undefined ? {} : { pageSize }) });
    }
    if ("fileList" in props) {
        eventProps.onChange = (info: { fileList?: unknown[] }) => setProps({ fileList: info?.fileList || [] });
    }
    if ("selectedKeys" in props && !("targetKeys" in props)) {
        eventProps.onSelect = (selectedKeys: unknown) => setProps({ selectedKeys });
    }
    if ("checkedKeys" in props) {
        eventProps.onCheck = (checkedKeys: unknown) => setProps({ checkedKeys });
    }
    if ("expandedKeys" in props) {
        eventProps.onExpand = (expandedKeys: unknown) => setProps({ expandedKeys });
    }

    return eventProps;
};

export const getOptionLabel = (item: AntdOption): unknown => {
    return item.label ?? item.title ?? item.children ?? item.value ?? item.key;
};

export const normalizeOptions = (options: unknown, basePath?: unknown[]): unknown => {
    if (!Array.isArray(options)) {
        return options;
    }

    return options.map((item, index) => {
        if (!item || typeof item !== "object") {
            return item;
        }

        const option = item as AntdOption;
        const normalized: AntdOption = {
            ...option,
            label: renderDashSlotAtPath(
                getOptionLabel(option) as React.ReactNode,
                basePath ? [...basePath, index, "label"] : [index, "label"]
            ),
        };
        if (Object.prototype.hasOwnProperty.call(option, "options")) {
            normalized.options = normalizeOptions(
                option.options,
                basePath ? [...basePath, index, "options"] : [index, "options"]
            );
        }
        if (Object.prototype.hasOwnProperty.call(option, "children")) {
            normalized.children = normalizeOptions(
                option.children,
                basePath ? [...basePath, index, "children"] : [index, "children"]
            );
        }
        return normalized;
    });
};

/**
 * AutoComplete only accepts option objects, unlike Select which also accepts
 * shorthand values in some modes. Retain a string-array compatibility path
 * while always handing Ant Design its documented `{ value, label }` shape.
 */
export const normalizeAutoCompleteOptions = (options: unknown, basePath?: unknown[]): unknown => {
    if (!Array.isArray(options)) {
        return options;
    }

    return options.map((item, index) => {
        if (typeof item === "string" || typeof item === "number") {
            return { value: String(item), label: String(item) };
        }
        if (!item || typeof item !== "object") {
            return item;
        }

        const option = item as AntdOption;
        const normalized: AntdOption = {
            ...option,
            label: Object.prototype.hasOwnProperty.call(option, "label")
                ? renderDashSlotAtPath(
                      option.label as React.ReactNode,
                      basePath ? [...basePath, index, "label"] : [index, "label"]
                  )
                : option.value,
        };
        if (Object.prototype.hasOwnProperty.call(option, "options")) {
            normalized.options = normalizeAutoCompleteOptions(
                option.options,
                basePath ? [...basePath, index, "options"] : [index, "options"]
            );
        }
        return normalized;
    });
};

export const normalizeTransferDataSource = (dataSource: unknown, basePath?: unknown[]): unknown => {
    if (!Array.isArray(dataSource)) {
        return dataSource;
    }

    return dataSource.map((item, index) => {
        if (!item || typeof item !== "object") {
            return item;
        }

        const option = item as AntdOption;
        const label = getOptionLabel(option);
        const labelField =
            option.label != null
                ? "label"
                : option.title != null
                  ? "title"
                  : option.children != null
                    ? "children"
                    : option.value != null
                      ? "value"
                      : "key";
        return {
            ...option,
            title: option.title ?? label,
            label: renderDashSlotAtPath(
                label as React.ReactNode,
                basePath ? [...basePath, index, labelField] : undefined
            ),
            description: option.description ?? label,
        };
    });
};

/** Keep Upload's browser File and XMLHttpRequest instances out of Dash props. */
export const normalizeUploadFileList = (fileList: unknown): unknown[] => {
    if (!Array.isArray(fileList)) {
        return [];
    }

    return fileList.map((file) => {
        if (!file || typeof file !== "object") {
            return file;
        }
        const source = file as Record<string, unknown>;
        const response = source.response;
        return {
            uid: source.uid,
            name: source.name,
            status: source.status,
            percent: source.percent,
            size: source.size,
            type: source.type,
            url: source.url,
            thumbUrl: source.thumbUrl,
            response: isPlainObject(response) || Array.isArray(response) ? response : undefined,
            error: source.error ? String(source.error) : undefined,
        };
    });
};

export const renderRefableChild = (children: React.ReactNode): React.ReactElement => {
    return (
        <span data-dac-ref-target style={{ display: "inline-block" }}>
            {children}
        </span>
    );
};

const isDashComponentDescriptor = (value: unknown): value is { namespace: string; type: string; props: unknown } => {
    return (
        !!value &&
        typeof value === "object" &&
        typeof (value as { namespace?: unknown }).namespace === "string" &&
        typeof (value as { type?: unknown }).type === "string" &&
        "props" in value
    );
};

const isDashRenderedElement = (value: unknown): boolean =>
    React.isValidElement(value) &&
    !!value.props &&
    typeof value.props === "object" &&
    ("_passedComponent" in value.props || "_dashprivate_layout" in value.props);

const isDashSlotValue = (value: unknown): boolean => isDashComponentDescriptor(value) || isDashRenderedElement(value);

export const renderDashSlot = (slot: React.ReactNode): React.ReactNode => {
    return renderDashSlotAtPath(slot);
};

export const renderDashSlotAtPath = (
    slot: React.ReactNode,
    basePath?: unknown[],
    componentKey?: number | null
): React.ReactNode => {
    if (Array.isArray(slot)) {
        return slot.map((item, index) =>
            renderDashSlotAtPath(item as React.ReactNode, basePath ? [...basePath, index] : undefined, index)
        );
    }

    if (isDashComponentDescriptor(slot)) {
        return basePath
            ? (newRenderDashComponent(slot, componentKey ?? null, basePath) as React.ReactNode)
            : (renderDashComponent(slot, componentKey ?? null) as React.ReactNode);
    }

    return slot;
};

const MENU_ITEM_SLOT_PROPS = ["label", "icon", "extra"] as const;

export const normalizeMenuItems = <T,>(items: T, basePath?: unknown[]): T => {
    if (!Array.isArray(items)) {
        return items;
    }

    return items.map((item, index) => {
        if (!item || typeof item !== "object") {
            return item;
        }

        const itemPath = basePath ? [...basePath, index] : undefined;
        const option = item as AntdOption;
        const normalized: AntdOption = { ...option };
        delete normalized.onClick;

        if (typeof normalized.popupRender === "function") {
            const popupRenderer = normalized.popupRender as (...args: unknown[]) => React.ReactNode;
            normalized.popupRender = (...args: unknown[]) =>
                renderDashSlotAtPath(popupRenderer(...args), itemPath ? [...itemPath, "popupRender"] : undefined);
        }

        MENU_ITEM_SLOT_PROPS.forEach((prop) => {
            if (Object.prototype.hasOwnProperty.call(normalized, prop)) {
                const slot = renderDashSlotAtPath(
                    normalized[prop] as React.ReactNode,
                    itemPath ? [...itemPath, prop] : undefined
                );
                // Ant Design clones the icon element to attach its semantic
                // menu-item-icon class. A native slot keeps that class outside
                // the Dash component boundary so the built-in icon spacing applies.
                normalized[prop] = prop === "icon" && isDashSlotValue(option[prop]) ? <span>{slot}</span> : slot;
            }
        });

        if (typeof normalized.href === "string") {
            normalized.label = (
                <NavigationLink
                    href={normalized.href}
                    target={normalized.target as React.HTMLAttributeAnchorTarget | undefined}
                    refresh={Boolean(normalized.refresh)}
                    disabled={Boolean(normalized.disabled)}
                >
                    {normalized.label as React.ReactNode}
                </NavigationLink>
            );
            delete normalized.href;
            delete normalized.target;
            delete normalized.refresh;
        }

        if (Array.isArray(option.children)) {
            normalized.children = normalizeMenuItems(option.children, itemPath ? [...itemPath, "children"] : undefined);
        }

        return normalized;
    }) as T;
};

export const normalizeItemSlots = <T,>(items: T, slotProps: readonly string[], basePath?: unknown[]): T => {
    if (!Array.isArray(items)) {
        return items;
    }

    return items.map((item, index) => {
        if (!item || typeof item !== "object") {
            return item;
        }

        const itemPath = basePath ? [...basePath, index] : undefined;
        const normalized: AntdOption = { ...(item as AntdOption) };
        delete normalized.onClick;

        slotProps.forEach((prop) => {
            if (Object.prototype.hasOwnProperty.call(normalized, prop)) {
                normalized[prop] = renderDashSlotAtPath(
                    normalized[prop] as React.ReactNode,
                    itemPath ? [...itemPath, prop] : undefined
                );
            }
        });

        if (Array.isArray(normalized.children)) {
            normalized.children = normalizeItemSlots(
                normalized.children,
                slotProps,
                itemPath ? [...itemPath, "children"] : undefined
            );
        }

        return normalized;
    }) as T;
};

export const renderRefableSlot = (slot: React.ReactNode): React.ReactElement => {
    return renderRefableChild(renderDashSlot(slot));
};

interface TypographyCopyableState {
    onCopy?: () => void;
}

export const normalizeTypographyCopyable = (
    copyable: unknown,
    context: Record<string, unknown> = {},
    state: TypographyCopyableState = {}
): unknown => {
    if (!isPlainObject(copyable)) {
        if (!copyable || !state.onCopy) {
            return copyable;
        }
        return { onCopy: state.onCopy };
    }

    const normalized = { ...(resolveProp(copyable, context) as Record<string, unknown>) };
    if (state.onCopy) {
        normalized.onCopy = state.onCopy;
    }

    if (Object.prototype.hasOwnProperty.call(normalized, "icon")) {
        normalized.icon = renderDashSlotAtPath(normalized.icon as React.ReactNode, ["copyable", "icon"]);
    }
    if (Object.prototype.hasOwnProperty.call(normalized, "tooltips")) {
        normalized.tooltips = renderDashSlotAtPath(normalized.tooltips as React.ReactNode, ["copyable", "tooltips"]);
    }

    return normalized;
};

interface TypographyEditableState {
    text?: string;
    onChange?: (value: string) => void;
    onStart?: () => void;
    onCancel?: () => void;
    onEnd?: () => void;
}

export const normalizeTypographyEditable = (
    editable: unknown,
    context: Record<string, unknown> = {},
    state: TypographyEditableState = {}
): unknown => {
    if (!isPlainObject(editable)) {
        if (
            !editable ||
            (!state.onChange && !state.onStart && !state.onCancel && !state.onEnd && state.text === undefined)
        ) {
            return editable;
        }
        return {
            ...(state.text === undefined ? {} : { text: state.text }),
            ...(state.onChange ? { onChange: state.onChange } : {}),
            ...(state.onStart ? { onStart: state.onStart } : {}),
            ...(state.onCancel ? { onCancel: state.onCancel } : {}),
            ...(state.onEnd ? { onEnd: state.onEnd } : {}),
        };
    }

    const normalized = { ...(resolveProp(editable, context) as Record<string, unknown>) };
    if (state.text !== undefined) {
        normalized.text = state.text;
    }
    if (state.onChange) {
        normalized.onChange = state.onChange;
    }
    if (state.onStart) {
        normalized.onStart = state.onStart;
    }
    if (state.onCancel) {
        normalized.onCancel = state.onCancel;
    }
    if (state.onEnd) {
        normalized.onEnd = state.onEnd;
    }

    if (Object.prototype.hasOwnProperty.call(normalized, "icon")) {
        normalized.icon = renderDashSlotAtPath(normalized.icon as React.ReactNode, ["editable", "icon"]);
    }
    if (Object.prototype.hasOwnProperty.call(normalized, "tooltip")) {
        normalized.tooltip = renderDashSlotAtPath(normalized.tooltip as React.ReactNode, ["editable", "tooltip"]);
    }
    if (Object.prototype.hasOwnProperty.call(normalized, "enterIcon")) {
        normalized.enterIcon = renderDashSlotAtPath(normalized.enterIcon as React.ReactNode, ["editable", "enterIcon"]);
    }

    return normalized;
};

interface TypographyEllipsisState {
    expanded?: boolean;
    onExpand?: (_event: React.MouseEvent<HTMLElement>, info: { expanded: boolean }) => void;
    onEllipsis?: (ellipsis: boolean) => void;
}

export const normalizeTypographyEllipsis = (
    ellipsis: unknown,
    context: Record<string, unknown> = {},
    state: TypographyEllipsisState = {}
): unknown => {
    if (!isPlainObject(ellipsis)) {
        if (!ellipsis || (!state.onExpand && !state.onEllipsis && state.expanded === undefined)) {
            return ellipsis;
        }
        return {
            ...(state.expanded === undefined ? {} : { expanded: state.expanded }),
            ...(state.onExpand ? { onExpand: state.onExpand } : {}),
            ...(state.onEllipsis ? { onEllipsis: state.onEllipsis } : {}),
        };
    }

    const normalized = { ...(resolveProp(ellipsis, context) as Record<string, unknown>) };
    if (state.expanded !== undefined) {
        normalized.expanded = state.expanded;
    }
    if (state.onExpand) {
        normalized.onExpand = state.onExpand;
    }
    if (state.onEllipsis) {
        normalized.onEllipsis = state.onEllipsis;
    }

    if (Object.prototype.hasOwnProperty.call(normalized, "symbol")) {
        normalized.symbol = renderDashSlotAtPath(normalized.symbol as React.ReactNode, ["ellipsis", "symbol"]);
    }
    if (Object.prototype.hasOwnProperty.call(normalized, "tooltip")) {
        if (isPlainObject(normalized.tooltip) && Object.prototype.hasOwnProperty.call(normalized.tooltip, "title")) {
            normalized.tooltip = {
                ...normalized.tooltip,
                title: renderDashSlotAtPath(normalized.tooltip.title as React.ReactNode, [
                    "ellipsis",
                    "tooltip",
                    "title",
                ]),
            };
        } else {
            normalized.tooltip = renderDashSlotAtPath(normalized.tooltip as React.ReactNode, ["ellipsis", "tooltip"]);
        }
    }

    return normalized;
};

interface DefaultConfigProviderProps {
    children: React.ReactElement;
    config?: {
        locale?: unknown;
        direction?: "ltr" | "rtl";
        componentSize?: "small" | "middle" | "large";
    };
}

const DefaultConfigProvider = ({ children, config = {} }: DefaultConfigProviderProps) => {
    const parentConfig = React.useContext(ConfigProvider.ConfigContext);
    const { direction, componentSize } = config;
    const locale = useAntdLocale(config.locale) || parentConfig.locale || DEFAULT_ANTD_LOCALE;

    return (
        <ConfigProvider locale={locale} direction={direction} componentSize={componentSize}>
            {children}
        </ConfigProvider>
    );
};

export const withDefaultConfigProvider = (
    element: React.ReactElement,
    config: DefaultConfigProviderProps["config"] = {}
): React.ReactElement => <DefaultConfigProvider config={config}>{element}</DefaultConfigProvider>;

export const renderAntdComponent = <P extends DashBaseProps & { children?: React.ReactNode }>(
    Component: React.ComponentType<any>, // eslint-disable-line @typescript-eslint/no-explicit-any
    props: P,
    extraProps: Record<string, unknown> = {}
): React.ReactElement => {
    const { children, loading_state } = props;
    // This render helper is invoked as the complete body of a function component.
    // eslint-disable-next-line react-hooks/rules-of-hooks
    const dashEventProps = useAntdDashEventProps(props as unknown as Record<string, unknown>);
    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            {...dashEventProps}
            {...extraProps}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as {
            locale?: Locale;
            direction?: "ltr" | "rtl";
            componentSize?: "small" | "middle" | "large";
        }
    );
};
