import React from "react";
import AntdBreadcrumb from "antd/es/breadcrumb";
import { BreadcrumbProps } from "props/breadcrumb";
import { cleanAntdProps, normalizeItemSlots, normalizeMenuItems } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { NavigationLink } from "utils/links";

/** Breadcrumb */
const Breadcrumb = (props: BreadcrumbProps) => {
    const { children, items, loading_state, activeKey, n_clicks, setProps, ...antdProps } = props;
    void activeKey;
    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(
        items,
        ["title", "separator", "dropdownIcon"],
        [...componentPath, "props", "items"]
    );
    const itemsWithMenus = Array.isArray(normalizedItems)
        ? normalizedItems.map((item, index) => {
              if (!item || typeof item !== "object") {
                  return item;
              }

              const itemKey = "key" in item ? item.key : item.href || item.path || String(index);
              const { href, target, refresh, ...itemProps } = item;
              return {
                  ...itemProps,
                  ...(href
                      ? {
                            title: (
                                <NavigationLink href={href} target={target} refresh={refresh}>
                                    {item.title}
                                </NavigationLink>
                            ),
                        }
                      : {}),
                  ...(item.menu
                      ? {
                            menu: {
                                ...item.menu,
                                items: normalizeMenuItems(item.menu.items, [
                                    ...componentPath,
                                    "props",
                                    "items",
                                    index,
                                    "menu",
                                    "items",
                                ]),
                                onClick: ({ key }: { key: React.Key }) =>
                                    setProps?.({ activeKey: String(key), n_clicks: (n_clicks || 0) + 1 }),
                            },
                        }
                      : {
                            onClick: () => setProps?.({ activeKey: String(itemKey), n_clicks: (n_clicks || 0) + 1 }),
                        }),
              };
          })
        : normalizedItems;
    const Component = AntdBreadcrumb as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            items={itemsWithMenus}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Breadcrumb;
