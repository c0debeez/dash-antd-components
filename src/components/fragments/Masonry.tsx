import React from "react";
import AntdMasonry from "antd/es/masonry";
import { MasonryProps } from "props/layout";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

const cleanMasonryProps = (props: MasonryProps): Record<string, unknown> => {
    const cleaned = cleanAntdProps(props as unknown as Record<string, unknown>);
    delete cleaned.layoutData;
    return cleaned;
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
              const masonryItem = item as unknown as Record<string, unknown>;
              const itemPath = [...componentPath, "props", "items", index];
              const { children: itemContent, ...itemProps } = cleanAntdProps(masonryItem);
              if (masonryItem.key !== undefined) {
                  itemProps.key = masonryItem.key;
              }
              if (itemContent !== undefined && itemContent !== null) {
                  itemChildren.set(
                      (itemProps.key as React.Key | undefined) ?? index,
                      renderDashSlotAtPath(itemContent as React.ReactNode, [...itemPath, "children"])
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
        return typeof resolvedItemRender === "function"
            ? renderDashSlotAtPath(resolvedItemRender(item) as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "itemRender",
                  itemKey,
              ])
            : null;
    };
    const handleLayoutChange = (layoutData: Array<{ key: string | number; column: number }>) => {
        setProps?.({
            layoutData: layoutData.map(({ key, column }) => ({ key, column })),
        });
    };

    return (
        <Component
            {...cleanMasonryProps(props)}
            items={normalizedItems}
            itemRender={itemChildren.size || resolvedItemRender ? renderItem : undefined}
            classNames={resolveProp(props.classNames, { props })}
            styles={resolveProp(props.styles, { props })}
            onLayoutChange={id !== undefined && id !== null && setProps ? handleLayoutChange : undefined}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Masonry;
