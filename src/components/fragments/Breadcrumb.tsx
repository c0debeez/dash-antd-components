import React from "react";
import AntdBreadcrumb from "antd/es/breadcrumb";
import { BreadcrumbItemType, BreadcrumbProps } from "props/breadcrumb";
import { cleanAntdProps, normalizeItemSlots, normalizeMenuItems, renderDashSlotAtPath } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { NavigationLink } from "utils/links";

type ResolvedBreadcrumbItem = Omit<BreadcrumbItemType, "menu"> & {
    menu?: NonNullable<BreadcrumbItemType["menu"]> & {
        onClick?: (info: { key: React.Key }) => void;
    };
};

/** Breadcrumb */
const Breadcrumb = (props: BreadcrumbProps) => {
    const {
        children,
        items,
        routes,
        params,
        itemRender,
        classNames,
        styles,
        loading_state,
        activeKey,
        n_clicks,
        setProps,
        ...antdProps
    } = props;
    void activeKey;
    const componentPath = getContextPath();
    const functionContext = {
        component: "Breadcrumb",
        id: antdProps.id,
        props: { ...antdProps, items, routes, params },
    };
    const interpolateParams = (value: unknown) => {
        if (typeof value !== "string" || !params || typeof params !== "object") {
            return value;
        }
        return value.replace(/:([A-Za-z0-9_]+)/g, (placeholder, key: string) => {
            const replacement = (params as Record<string, unknown>)[key];
            return replacement === undefined || replacement === null || typeof replacement === "object"
                ? placeholder
                : String(replacement);
        });
    };
    const normalizeItems = (source: BreadcrumbItemType[] | undefined, propName: "items" | "routes") => {
        const normalizedItems = normalizeItemSlots(
            source,
            ["title", "separator", "dropdownIcon"],
            [...componentPath, "props", propName]
        );

        return Array.isArray(normalizedItems)
            ? normalizedItems.map((rawItem, index) => {
                  const item = resolveProp(rawItem, {
                      ...functionContext,
                      item: rawItem,
                      index,
                  }) as ResolvedBreadcrumbItem;

                  if (!item || typeof item !== "object") {
                      return item;
                  }

                  const title = interpolateParams(item.title) as React.ReactNode;
                  const href = interpolateParams(item.href) as string | undefined;
                  const path = interpolateParams(item.path) as string | undefined;
                  const breadcrumbName = interpolateParams(item.breadcrumbName) as string | undefined;
                  const itemKey = item.key ?? href ?? path ?? String(index);
                  const {
                      href: _href,
                      path: _path,
                      breadcrumbName: _breadcrumbName,
                      target,
                      refresh,
                      menu,
                      ...itemProps
                  } = item;
                  void _href;
                  void _path;
                  void _breadcrumbName;

                  return {
                      ...itemProps,
                      ...(path !== undefined ? { path } : {}),
                      ...(breadcrumbName !== undefined ? { breadcrumbName } : {}),
                      ...(title !== undefined ? { title } : {}),
                      ...(href
                          ? {
                                title: (
                                    <NavigationLink href={href} target={target} refresh={refresh}>
                                        {title ?? breadcrumbName}
                                    </NavigationLink>
                                ),
                            }
                          : {}),
                      ...(menu
                          ? {
                                menu: {
                                    ...menu,
                                    items: normalizeMenuItems(menu.items, [
                                        ...componentPath,
                                        "props",
                                        propName,
                                        index,
                                        "menu",
                                        "items",
                                    ]),
                                    onClick: (info: { key: React.Key }) => {
                                        setProps?.({
                                            activeKey: String(info.key),
                                            n_clicks: (n_clicks || 0) + 1,
                                        });
                                    },
                                },
                            }
                          : {
                                onClick: () => {
                                    setProps?.({
                                        activeKey: String(itemKey),
                                        n_clicks: (n_clicks || 0) + 1,
                                    });
                                },
                            }),
                  };
              })
            : normalizedItems;
    };
    const itemsWithMenus = normalizeItems(items, "items");
    const routesWithMenus = normalizeItems(routes, "routes");
    const resolvedItemRender = resolveProp(itemRender, functionContext) as React.ComponentProps<
        typeof AntdBreadcrumb
    >["itemRender"];
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdBreadcrumb
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<
        typeof AntdBreadcrumb
    >["styles"];
    const Component = AntdBreadcrumb as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            items={itemsWithMenus}
            routes={routesWithMenus}
            itemRender={
                resolvedItemRender
                    ? (route, params, routes, paths) =>
                          renderDashSlotAtPath(resolvedItemRender(route, params, routes, paths), [
                              ...componentPath,
                              "props",
                              "itemRender",
                              route?.path ?? route?.breadcrumbName ?? "item",
                          ])
                    : undefined
            }
            params={params}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Breadcrumb;
