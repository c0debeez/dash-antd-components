import React from "react";
import AntdMasonry from "antd/es/masonry";
import { MasonryProps } from "props/layout";
import { cleanAntdProps, renderDashSlotAtPath } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Masonry */
const Masonry = (props: MasonryProps) => {
    const { children, items, loading_state, n_layout_changes = 0, setProps } = props;
    const Component = AntdMasonry as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedItems = Array.isArray(items)
        ? items.map((item, index) => {
              if (!item || typeof item !== "object") {
                  return item;
              }
              const masonryItem = item as unknown as Record<string, unknown>;
              return {
                  ...masonryItem,
                  children: renderDashSlotAtPath(masonryItem.children as React.ReactNode, ["items", index, "children"]),
              };
          })
        : items;

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            items={normalizedItems}
            styles={resolveProp(props.styles, { props })}
            onLayoutChange={(layout: Array<Record<string, unknown>>) =>
                setProps?.({ layout, n_layout_changes: n_layout_changes + 1 })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Masonry;
