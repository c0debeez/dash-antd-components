import React from "react";
import AntdMasonry from "antd/es/masonry";
import { MasonryProps } from "props/layout";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getChildLayout, getChildProps, getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type DashComponentDescriptor = {
    namespace: string;
    props: Record<string, unknown>;
    type: string;
};

const isMasonryItemDescriptor = (item: unknown): item is DashComponentDescriptor =>
    !!item &&
    typeof item === "object" &&
    (item as Partial<DashComponentDescriptor>).type === "MasonryItem" &&
    (item as Partial<DashComponentDescriptor>).namespace === "dash_antd_components" &&
    !!(item as Partial<DashComponentDescriptor>).props;

const getMasonryItemProps = (item: unknown): Record<string, unknown> => {
    if (isMasonryItemDescriptor(item)) {
        return item.props;
    }
    if (React.isValidElement(item)) {
        try {
            const childProps = getChildProps(item);
            if (childProps && typeof childProps === "object") {
                return childProps as Record<string, unknown>;
            }
        } catch {
            // Fall back to the rendered element props below.
        }
        return (item.props || {}) as Record<string, unknown>;
    }
    return (item || {}) as Record<string, unknown>;
};

const updateMasonryItemColumn = (item: unknown, column: unknown): unknown => {
    if (typeof column !== "number") return item;
    if (isMasonryItemDescriptor(item)) {
        if (item.props.column === column) return item;
        return {
            ...item,
            props: {
                ...item.props,
                column,
            },
        };
    }
    if (React.isValidElement(item)) {
        try {
            const childLayout = getChildLayout(item);
            const childProps = childLayout.props as Record<string, unknown> | undefined;
            if (childLayout.type === "MasonryItem" && childProps) {
                return {
                    namespace: "dash_antd_components",
                    type: "MasonryItem",
                    props: childProps.column === column ? childProps : { ...childProps, column },
                };
            }
        } catch {
            const itemProps = getMasonryItemProps(item);
            return {
                ...itemProps,
                column,
            };
        }
        const itemProps = getMasonryItemProps(item);
        return { ...itemProps, column };
    }
    if (item && typeof item === "object") {
        const itemRecord = item as Record<string, unknown>;
        return itemRecord.column === column ? item : { ...itemRecord, column };
    }
    return item;
};

/** Masonry */
const Masonry = (props: MasonryProps) => {
    const { children, id, items, itemRender, loading_state, setProps } = props;
    const componentPath = getContextPath();
    const Component = AntdMasonry as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const itemChildren = new Map<React.Key | number, React.ReactNode>();
    const normalizedItems = Array.isArray(items)
        ? items.map((item, index) => {
              if (!item || typeof item !== "object") {
                  return item;
              }
              const descriptor = isMasonryItemDescriptor(item);
              const masonryItem = getMasonryItemProps(item);
              const itemPath = [...componentPath, "props", "items", index];
              const { children: itemContent, ...itemProps } = cleanAntdProps(masonryItem);
              if (masonryItem.key !== undefined) {
                  itemProps.key = masonryItem.key;
              }
              if (itemContent !== undefined && itemContent !== null) {
                  itemChildren.set(
                      (itemProps.key as React.Key | undefined) ?? index,
                      renderDashSlotAtPath(
                          itemContent as React.ReactNode,
                          descriptor ? [...itemPath, "props", "children"] : [...itemPath, "children"]
                      )
                  );
              }
              return itemProps;
          })
        : items;
    const resolvedItemRender = resolveProp(itemRender, { props });
    // Writing a component-valued items array through setProps creates Dash
    // components outside the renderer layout and leaves ExternalWrapper paths stale.
    const canSynchronizeLayout = itemChildren.size === 0;
    const renderItem = (item: Record<string, unknown>) => {
        const itemKey = (item.key as React.Key | undefined) ?? (item.index as number);
        if (itemChildren.has(itemKey)) {
            return itemChildren.get(itemKey);
        }
        return typeof resolvedItemRender === "function"
            ? renderDashSlotAtPath(resolvedItemRender(item) as React.ReactNode, ["itemRender", itemKey])
            : null;
    };
    const handleLayoutChange = (layoutItems: Array<Record<string, unknown>>) => {
        const columns = new Map(layoutItems.map((item, index) => [item.key ?? index, item.column]));
        let itemsChanged = false;
        const nextItems = Array.isArray(items)
            ? items.map((item, index) => {
                  const itemProps = getMasonryItemProps(item);
                  const itemKey = (itemProps.key as string | number | undefined) ?? index;
                  const column = columns.get(itemKey);
                  if (typeof column === "number" && itemProps.column !== column) {
                      itemsChanged = true;
                  }
                  return updateMasonryItemColumn(item, column);
              })
            : items;
        if (itemsChanged) {
            setProps?.({ items: nextItems });
        }
    };

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            items={normalizedItems}
            itemRender={itemChildren.size || resolvedItemRender ? renderItem : undefined}
            classNames={resolveProp(props.classNames, { props })}
            styles={resolveProp(props.styles, { props })}
            onLayoutChange={
                canSynchronizeLayout && id !== undefined && id !== null && setProps ? handleLayoutChange : undefined
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Masonry;
