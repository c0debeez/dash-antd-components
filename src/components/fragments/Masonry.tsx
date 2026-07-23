import React from "react";
import AntdMasonry from "antd/es/masonry";
import { MasonryProps } from "props/layout";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getChildProps, getContextPath, getLoadingState } from "utils/dash3";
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
            return getChildProps(
                item as {
                    props?: {
                        componentPath?: unknown;
                        _dashprivate_layout?: { type: unknown; props: unknown };
                    };
                }
            ) as Record<string, unknown>;
        } catch {
            return (item.props || {}) as Record<string, unknown>;
        }
    }
    return (item || {}) as Record<string, unknown>;
};

/** Masonry */
const Masonry = (props: MasonryProps) => {
    const { children, items, itemRender, loading_state, n_layout_changes = 0, setProps } = props;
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
    const renderItem = (item: Record<string, unknown>) => {
        const itemKey = (item.key as React.Key | undefined) ?? (item.index as number);
        if (itemChildren.has(itemKey)) {
            return itemChildren.get(itemKey);
        }
        return typeof resolvedItemRender === "function" ? resolvedItemRender(item) : null;
    };

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            items={normalizedItems}
            itemRender={itemChildren.size || resolvedItemRender ? renderItem : undefined}
            classNames={resolveProp(props.classNames, { props })}
            styles={resolveProp(props.styles, { props })}
            onLayoutChange={(layout: Array<Record<string, unknown>>) =>
                setProps?.({
                    layout: layout.map(({ key, column }) => ({ key, column })),
                    n_layout_changes: n_layout_changes + 1,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Masonry;
