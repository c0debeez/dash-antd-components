import { inputCounters, useDashValue } from "../../hooks/useDashInputEvents";
import React, { useCallback, useEffect, useMemo, useRef } from "react";
import AntdTreeSelect from "antd/es/tree-select";
import { TreeSelectProps } from "props/dataEntry/TreeSelect";
import type { IconProps } from "props/general/Icon";
import {
    cleanAntdProps,
    normalizeInputSlots,
    renderDashSlotAtPath,
    sanitizeForDash,
    withDefaultConfigProvider,
} from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";
import { resolveIcon } from "./icons/generated/registry";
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

const TreeNodeIcon = ({ icon }: { icon: string }) => {
    const VariantIcon = resolveIcon(icon) as React.ComponentType<Partial<IconProps>>;
    return (
        <AsyncBoundary componentName="TreeSelectIcon" group="data-entry" fallback={null}>
            <VariantIcon icon={icon as IconProps["icon"]} />
        </AsyncBoundary>
    );
};

const isBuiltInIconName = (icon: unknown): icon is string =>
    typeof icon === "string" && /-(outlined|filled|twotone)$/.test(icon);

const normalizeTreeData = (
    items: unknown,
    fieldNames: Record<string, unknown>,
    basePath: unknown[],
    functionContext: Record<string, unknown>
): unknown => {
    if (!Array.isArray(items)) {
        return items;
    }

    const labelField = typeof fieldNames.label === "string" ? fieldNames.label : "title";
    const childrenField = typeof fieldNames.children === "string" ? fieldNames.children : "children";
    return items.map((item, index) => {
        if (!isPlainObject(item)) {
            return item;
        }

        const node = { ...item };
        const itemPath = [...basePath, index];
        [labelField, "title", "label", "icon", "switcherIcon"].forEach((field) => {
            if (!Object.prototype.hasOwnProperty.call(item, field)) return;
            const rawValue = item[field];
            const value =
                field === "icon" || field === "switcherIcon" ? resolveProp(rawValue, functionContext) : rawValue;
            node[field] =
                field === "icon" && isBuiltInIconName(value) ? (
                    <TreeNodeIcon icon={value} />
                ) : typeof value === "function" ? (
                    (...args: unknown[]) => renderDashSlotAtPath(value(...args))
                ) : (
                    renderDashSlotAtPath(value as React.ReactNode, [...itemPath, field])
                );
        });
        return {
            ...node,
            ...(Array.isArray(node[childrenField])
                ? {
                      [childrenField]: normalizeTreeData(
                          node[childrenField],
                          fieldNames,
                          [...itemPath, childrenField],
                          functionContext
                      ),
                  }
                : {}),
        };
    });
};

/** TreeSelect */
const TreeSelect = (props: TreeSelectProps) => {
    const dashProps = props as TreeSelectDashProps;
    const {
        changeExtra: _changeExtra,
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
    const functionContext = useMemo(
        () => ({ component: "TreeSelect", id: antdProps.id, props }),
        [antdProps.id, props]
    );
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const resolvedFieldNames = resolvedAntdProps.fieldNames;
    const normalizedTreeData = useMemo(
        () =>
            normalizeTreeData(
                treeData,
                isPlainObject(resolvedFieldNames) ? resolvedFieldNames : {},
                [...componentPath, "props", "treeData"],
                functionContext
            ),
        [componentPath, functionContext, resolvedFieldNames, treeData]
    );
    const { local, change, flush } = useDashValue(props.value, props.debounce, setProps);
    const counters = inputCounters(props as unknown as Record<string, unknown>, "keyboard", flush);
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
            if (typeof resolvedAntdProps.onChange === "function") {
                resolvedAntdProps.onChange(value, labels, extra);
            }
            change(value, {
                selectedLabels: sanitizeForDash(labels),
                changeExtra: sanitizeForDash(extra),
            });
        },
        [change, resolvedAntdProps]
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
    const onTreeLoad = useCallback(
        (keys: unknown) => setProps?.({ treeLoadedKeys: sanitizeForDash(keys) }),
        [setProps]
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
                setProps?.({ loadedNode: sanitizeForDash(node) });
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
            : resolvedShowSearch === true ||
                isPlainObject(resolvedShowSearch) ||
                searchValue !== undefined ||
                resolvedAntdProps.multiple ||
                resolvedAntdProps.treeCheckable
              ? {
                    ...showSearchConfig,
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
    const resolvedSwitcherIcon = resolvedAntdProps.switcherIcon;
    const switcherIcon =
        typeof resolvedSwitcherIcon === "function"
            ? (...args: unknown[]) => renderDashSlotAtPath(resolvedSwitcherIcon(...args))
            : renderDashSlotAtPath(resolvedSwitcherIcon as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "switcherIcon",
              ]);
    const resolvedTreeLine = resolvedAntdProps.treeLine;
    const leafIcon = isPlainObject(resolvedTreeLine) ? resolvedTreeLine.showLeafIcon : undefined;
    const treeLine = isPlainObject(resolvedTreeLine)
        ? {
              ...resolvedTreeLine,
              showLeafIcon:
                  typeof leafIcon === "function"
                      ? (...args: unknown[]) => renderDashSlotAtPath(leafIcon(...args))
                      : renderDashSlotAtPath(leafIcon as React.ReactNode, [
                            ...componentPath,
                            "props",
                            "treeLine",
                            "showLeafIcon",
                        ]),
          }
        : resolvedTreeLine;
    const treeTitleRender =
        typeof resolvedTitleRender === "function"
            ? (node: unknown) => renderDashSlotAtPath(resolvedTitleRender(node))
            : resolvedTitleRender;
    const resolvedPopupRender = resolvedAntdProps.popupRender;
    const popupRender =
        typeof resolvedPopupRender === "function"
            ? (menu: React.ReactElement) => renderDashSlotAtPath(resolvedPopupRender(menu))
            : resolvedPopupRender;
    const resolvedMaxTagPlaceholder = resolvedAntdProps.maxTagPlaceholder;
    const maxTagPlaceholder =
        typeof resolvedMaxTagPlaceholder === "function"
            ? (omittedValues: unknown[]) => renderDashSlotAtPath(resolvedMaxTagPlaceholder(omittedValues))
            : renderDashSlotAtPath(resolvedMaxTagPlaceholder as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "maxTagPlaceholder",
              ]);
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
        return renderDashSlotAtPath(renderer(...args) as React.ReactNode, undefined, index);
    }, []);

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            {...counters}
            value={setProps ? local : resolvedAntdProps.value}
            allowClear={allowClear}
            loadData={resolvedLoadData === true || typeof resolvedLoadData === "function" ? loadData : undefined}
            maxTagPlaceholder={maxTagPlaceholder}
            notFoundContent={renderDashSlotAtPath(resolvedAntdProps.notFoundContent as React.ReactNode, [
                ...componentPath,
                "props",
                "notFoundContent",
            ])}
            prefix={renderDashSlotAtPath(resolvedAntdProps.prefix as React.ReactNode, [
                ...componentPath,
                "props",
                "prefix",
            ])}
            popupRender={popupRender}
            showSearch={showSearch}
            suffixIcon={renderDashSlotAtPath(resolvedAntdProps.suffixIcon as React.ReactNode, [
                ...componentPath,
                "props",
                "suffixIcon",
            ])}
            switcherIcon={switcherIcon}
            tagRender={typeof resolvedTagRender === "function" ? tagRender : undefined}
            treeTitleRender={treeTitleRender}
            treeLine={treeLine}
            treeData={normalizedTreeData}
            onChange={onChange}
            onClear={onClear}
            onFocus={onFocus}
            onOpenChange={onOpenChange}
            onPopupScroll={onPopupScroll}
            onSelect={onSelect}
            onTreeExpand={onTreeExpand}
            onTreeLoad={onTreeLoad}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default TreeSelect;
