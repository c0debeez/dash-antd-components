import React, { useEffect, useRef } from "react";
import { Listy as AntdListy, theme } from "antd";
import type { ListyProps as AntdListyProps, ListyRef } from "antd";
import { ListyItem, ListyProps } from "props/dataDisplay/Listy";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Listy */
const Listy = (props: ListyProps) => {
    const { itemRender, loading_state, scrollTo, setProps } = props;
    const componentPath = getContextPath();
    const { token } = theme.useToken();
    const ref = useRef<ListyRef>(null);
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.scrollTo;
    delete resolved.scrollPosition;
    delete resolved.itemRender;
    resolved.style = {
        "--rc-virtual-list-scrollbar-bg": token.colorFillSecondary,
        ...(resolved.style as React.CSSProperties | undefined),
    } as React.CSSProperties;

    useEffect(() => {
        if (scrollTo !== undefined) {
            ref.current?.scrollTo(scrollTo);
        }
    }, [scrollTo]);

    const resolvedGroup = resolved.group as
        | {
              key?: (item: ListyItem) => React.Key;
              title?: (groupKey: React.Key, items: ListyItem[]) => React.ReactNode;
          }
        | undefined;
    const normalizedGroup =
        resolvedGroup?.key && resolvedGroup.title
            ? {
                  key: resolvedGroup.key,
                  title: (groupKey: React.Key, items: ListyItem[]) =>
                      renderDashSlotAtPath(resolvedGroup.title?.(groupKey, items), [
                          ...componentPath,
                          "props",
                          "group",
                          "title",
                          groupKey,
                      ]),
              }
            : undefined;
    const resolvedItemRender =
        itemRender && typeof itemRender !== "string"
            ? (resolveProp(itemRender, { props }) as ((item: ListyItem, index: number) => React.ReactNode) | undefined)
            : undefined;
    const itemField = typeof itemRender === "string" ? itemRender : "children";
    const renderItem = (item: ListyItem, index: number) => {
        const content = resolvedItemRender ? resolvedItemRender(item, index) : item[itemField];
        const contentPath = resolvedItemRender
            ? [...componentPath, "props", "itemRender", index]
            : [...componentPath, "props", "items", index, itemField];
        // ExternalWrapper owns an imperative DOM mount. Remount it when a row
        // changes position so its Dash component path cannot remain stale.
        return renderDashSlotAtPath(content as React.ReactNode, contentPath, index);
    };

    return (
        <AntdListy<ListyItem>
            ref={ref}
            {...(resolved as unknown as AntdListyProps<ListyItem>)}
            group={normalizedGroup}
            itemRender={renderItem}
            onScroll={(event) => {
                const { clientHeight, scrollHeight, scrollTop } = event.currentTarget;
                setProps?.({ scrollPosition: { clientHeight, scrollHeight, scrollTop } });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Listy;
