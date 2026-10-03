import React, { useCallback, useEffect, useMemo, useRef } from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectProps } from "props/dataEntry/TreeSelect";
import type { IconProps } from "props/general/Icon";
import {
    cleanAntdProps,
    normalizeItemSlots,
    renderDashSlotAtPath,
    sanitizeForDash,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";
import { AsyncBoundary } from "./AsyncBoundary";

type TreeSelectDashProps = TreeSelectProps & {
    changeExtra?: unknown;
    loadedNode?: unknown;
    searchValue?: string;
    autoClearSearchValue?: boolean;
    filterTreeNode?: boolean | unknown;
    treeNodeFilterProp?: string;
    selectExtra?: unknown;
    selectedLabels?: unknown;
    selectedNode?: unknown;
    selectedValue?: unknown;
};

type PendingTreeLoad = {
    sourceTreeData: unknown;
    resolve: () => void;
    timeout: ReturnType<typeof setTimeout>;
};

const AsyncOutlinedIcon = React.lazy(
    () => import(/* webpackChunkName: "async-outlined-icon" */ "./icons/IconOutlined")
) as React.ComponentType<Partial<IconProps>>;
const AsyncFilledIcon = React.lazy(
    () => import(/* webpackChunkName: "async-filled-icon" */ "./icons/IconFilled")
) as React.ComponentType<Partial<IconProps>>;
const AsyncTwoToneIcon = React.lazy(
    () => import(/* webpackChunkName: "async-twotone-icon" */ "./icons/IconTwoTone")
) as React.ComponentType<Partial<IconProps>>;

const TreeNodeIcon = ({ icon }: { icon: string }) => {
    const VariantIcon = icon.endsWith("-filled")
        ? AsyncFilledIcon
        : icon.endsWith("-twotone")
          ? AsyncTwoToneIcon
          : AsyncOutlinedIcon;
    return (
        <AsyncBoundary componentName="TreeSelectIcon" group="data-entry" fallback={null}>
            <VariantIcon icon={icon as IconProps["icon"]} />
        </AsyncBoundary>
    );
};

const isBuiltInIconName = (icon: unknown): icon is string =>
    typeof icon === "string" && /-(outlined|filled|twotone)$/.test(icon);

const normalizeTreeIconNames = (items: unknown): unknown => {
    if (!Array.isArray(items)) {
        return items;
    }

    return items.map((item) => {
        if (!item || typeof item !== "object") {
            return item;
        }

        const node = item as Record<string, unknown>;
        return {
            ...node,
            ...(isBuiltInIconName(node.icon) ? { icon: <TreeNodeIcon icon={node.icon} /> } : {}),
            ...(Array.isArray(node.children) ? { children: normalizeTreeIconNames(node.children) } : {}),
        };
    });
};

/** TreeSelect */
const TreeSelect = (props: TreeSelectProps) => {
    const dashProps = props as TreeSelectDashProps;
    const {
        changeExtra: _changeExtra,
        children,
        autoClearSearchValue: _autoClearSearchValue,
        filterTreeNode: _filterTreeNode,
        loadedNode: _loadedNode,
        loading_state,
        searchValue,
        selectExtra: _selectExtra,
        selectedLabels: _selectedLabels,
        selectedNode: _selectedNode,
        selectedValue: _selectedValue,
        setProps,
        treeData,
        treeNodeFilterProp: _treeNodeFilterProp,
        ...antdProps
    } = dashProps;
    void _changeExtra;
    void _loadedNode;
    void _selectExtra;
    void _selectedLabels;
    void _selectedNode;
    void _selectedValue;
    void _autoClearSearchValue;
    void _filterTreeNode;
    void _treeNodeFilterProp;

    const Component = AntdTreeSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const componentPath = getContextPath();
    const functionContext = { component: "TreeSelect", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedTreeData = resolveProp(treeData, functionContext);
    const normalizedTreeData = useMemo(
        () =>
            normalizeItemSlots(
                normalizeTreeIconNames(resolvedTreeData),
                ["title", "icon", "switcherIcon"],
                [...componentPath, "props", "treeData"]
            ),
        [componentPath, resolvedTreeData]
    );
    const dashEventProps = useAntdDashEventProps({
        ...(props as unknown as Record<string, unknown>),
        value: props.value,
    });
    const resolvedShowSearch = resolvedAntdProps.showSearch;
    const showSearchConfig = useMemo(
        () => (isPlainObject(resolvedShowSearch) ? resolvedShowSearch : {}),
        [resolvedShowSearch]
    );
    const resolvedAllowClear = resolvedAntdProps.allowClear;
    const resolvedLoadData = resolvedAntdProps.loadData;
    const pendingTreeLoads = useRef<PendingTreeLoad[]>([]);

    useEffect(() => {
        const completed = pendingTreeLoads.current.filter((pending) => pending.sourceTreeData !== treeData);
        if (!completed.length) return;
        pendingTreeLoads.current = pendingTreeLoads.current.filter((pending) => pending.sourceTreeData === treeData);
        completed.forEach((pending) => {
            clearTimeout(pending.timeout);
            pending.resolve();
        });
    }, [treeData]);

    useEffect(
        () => () => {
            pendingTreeLoads.current.forEach((pending) => {
                clearTimeout(pending.timeout);
                pending.resolve();
            });
            pendingTreeLoads.current = [];
        },
        []
    );

    const onChange = useCallback(
        (value: unknown, labels: unknown, extra: unknown) => {
            if (typeof dashEventProps.onChange === "function") {
                dashEventProps.onChange(value, labels, extra);
            }
            setProps?.({
                selectedLabels: sanitizeForDash(labels),
                changeExtra: sanitizeForDash(extra),
            });
        },
        [dashEventProps, setProps]
    );
    const onSearch = useCallback(
        (nextSearchValue: string) => {
            if (typeof showSearchConfig.onSearch === "function") {
                showSearchConfig.onSearch(nextSearchValue);
            }
            setProps?.({ searchValue: nextSearchValue });
        },
        [setProps, showSearchConfig]
    );
    const onSelect = useCallback(
        (value: unknown, node: unknown, extra: unknown) => {
            if (typeof resolvedAntdProps.onSelect === "function") {
                resolvedAntdProps.onSelect(value, node, extra);
            }
            setProps?.({
                selectedValue: sanitizeForDash(value),
                selectedNode: sanitizeForDash(node),
                selectExtra: sanitizeForDash(extra),
            });
        },
        [resolvedAntdProps, setProps]
    );
    const onClear = useCallback(() => {
        if (typeof resolvedAntdProps.onClear === "function") {
            resolvedAntdProps.onClear();
        }
        setProps?.({
            selectedLabels: [],
            changeExtra: null,
        });
    }, [resolvedAntdProps, setProps]);
    const onFocus = useCallback(() => {
        if (typeof resolvedAntdProps.onFocus === "function") {
            resolvedAntdProps.onFocus();
        }
    }, [resolvedAntdProps]);
    const onPopupScroll = useCallback(
        (event: unknown) => {
            if (typeof resolvedAntdProps.onPopupScroll === "function") {
                resolvedAntdProps.onPopupScroll(event);
            }
        },
        [resolvedAntdProps]
    );
    const onTreeExpand = useCallback(
        (keys: unknown) => {
            if (typeof resolvedAntdProps.onTreeExpand === "function") {
                resolvedAntdProps.onTreeExpand(keys);
            }
            setProps?.({
                treeExpandedKeys: sanitizeForDash(keys),
            });
        },
        [resolvedAntdProps, setProps]
    );
    const loadData = useCallback(
        async (node: unknown) => {
            if (typeof resolvedLoadData === "function") {
                await resolvedLoadData(node);
                setProps?.({ loadedNode: sanitizeForDash(node) });
                return;
            }
            if (!setProps) return;

            await new Promise<void>((resolve) => {
                let timeout: ReturnType<typeof setTimeout>;
                const complete = () => {
                    clearTimeout(timeout);
                    pendingTreeLoads.current = pendingTreeLoads.current.filter(
                        (pending) => pending.resolve !== complete
                    );
                    resolve();
                };
                const pending: PendingTreeLoad = {
                    sourceTreeData: treeData,
                    resolve: complete,
                    timeout: (timeout = setTimeout(complete, 30_000)),
                };
                pendingTreeLoads.current.push(pending);
                setProps({ loadedNode: sanitizeForDash(node) });
            });
        },
        [resolvedLoadData, setProps, treeData]
    );
    const onOpenChange = useCallback(
        (open: boolean) => {
            if (typeof resolvedAntdProps.onOpenChange === "function") {
                resolvedAntdProps.onOpenChange(open);
            }
            setProps?.({ open });
        },
        [resolvedAntdProps, setProps]
    );
    const showSearch =
        resolvedShowSearch === false
            ? false
            : resolvedShowSearch === true || isPlainObject(resolvedShowSearch) || searchValue !== undefined
              ? {
                    ...showSearchConfig,
                    ...(searchValue === undefined ? {} : { searchValue }),
                    onSearch,
                }
              : resolvedShowSearch;
    const allowClear = isPlainObject(resolvedAllowClear)
        ? {
              ...resolvedAllowClear,
              ...(resolvedAllowClear.clearIcon == null
                  ? {}
                  : {
                        clearIcon: renderDashSlotAtPath(resolvedAllowClear.clearIcon as React.ReactNode, [
                            ...componentPath,
                            "props",
                            "allowClear",
                            "clearIcon",
                        ]),
                    }),
          }
        : resolvedAllowClear;
    const resolvedTitleRender = resolvedAntdProps.treeTitleRender;
    const treeTitleRender =
        typeof resolvedTitleRender === "function"
            ? (node: unknown) =>
                  renderDashSlotAtPath(resolvedTitleRender(node), [
                      "treeTitleRender",
                      (node as { value?: unknown })?.value ?? "node",
                  ])
            : resolvedTitleRender;
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactElement) => renderDashSlotAtPath(resolvedPopupRender(menu), ["popupRender"])
            : resolvedPopupRender;
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) =>
                  renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues), ["maxTagPlaceholder"])
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, ["maxTagPlaceholder"]);
    const resolvedTagRender = resolvedAntdProps.tagRender;
    const tagRenderRef = useRef(resolvedTagRender);
    tagRenderRef.current = resolvedTagRender;
    const tagRenderKeys = useRef(new Map<string, number>());
    const nextTagRenderKey = useRef(0);
    const tagRender = useCallback((...args: unknown[]) => {
        const renderer = tagRenderRef.current;
        if (typeof renderer !== "function") return renderer;
        const tagProps = args[0];
        const value = isPlainObject(tagProps) ? tagProps.value : undefined;
        const identity = `${typeof value}:${String(value)}`;
        let index = tagRenderKeys.current.get(identity);
        if (index === undefined) {
            index = nextTagRenderKey.current++;
            tagRenderKeys.current.set(identity, index);
        }
        return renderDashSlotAtPath(renderer(...args) as React.ReactNode, ["tagRender", index], index);
    }, []);

    return withDefaultConfigProvider(
        <Component
            {...resolvedAntdProps}
            {...dashEventProps}
            allowClear={allowClear}
            loadData={resolvedLoadData === undefined ? undefined : loadData}
            maxTagPlaceholder={maxTagPlaceholder}
            prefix={renderDashSlotAtPath(resolvedAntdProps.prefix as React.ReactNode, ["prefix"])}
            popupRender={popupRender}
            showSearch={showSearch}
            suffixIcon={renderDashSlotAtPath(resolvedAntdProps.suffixIcon as React.ReactNode, ["suffixIcon"])}
            switcherIcon={renderDashSlotAtPath(resolvedAntdProps.switcherIcon as React.ReactNode, ["switcherIcon"])}
            tagRender={typeof resolvedTagRender === "function" ? tagRender : undefined}
            treeTitleRender={treeTitleRender}
            treeData={normalizedTreeData}
            onChange={onChange}
            onClear={onClear}
            onFocus={onFocus}
            onOpenChange={onOpenChange}
            onPopupScroll={onPopupScroll}
            onSelect={onSelect}
            onTreeExpand={onTreeExpand}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default TreeSelect;
