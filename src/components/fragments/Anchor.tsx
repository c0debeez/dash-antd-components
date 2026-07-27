import React from "react";
import AntdAnchor from "antd/es/anchor";
import { AnchorProps } from "props/anchor";
import { cleanAntdProps, normalizeItemSlots } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Anchor */
const Anchor = ({
    items,
    affix = true,
    direction = "vertical",
    offsetTop = 0,
    bounds = 5,
    replace = false,
    showInkInFixed = false,
    targetContainer,
    getCurrentAnchor,
    onClick,
    onChange,
    classNames,
    styles,
    n_clicks,
    n_changes,
    activeLink,
    clickedLink,
    loading_state,
    setProps,
    ...others
}: AnchorProps) => {
    void clickedLink;

    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(items, ["title"], [...componentPath, "props", "items"]);
    const functionContext = { component: "Anchor", id: others.id, props: { ...others, items } };
    const resolvedGetCurrentAnchor = resolveProp(getCurrentAnchor, functionContext) as
        ((activeLink: string) => string) | undefined;
    const resolvedOnClick = resolveProp(onClick, functionContext) as
        ((event: React.MouseEvent<Element>, link: { title: React.ReactNode; href: string }) => void) | undefined;
    const resolvedOnChange = resolveProp(onChange, functionContext) as
        ((currentActiveLink: string) => void) | undefined;
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdAnchor
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdAnchor>["styles"];
    const resolvedAffix = resolveProp(affix, functionContext) as React.ComponentProps<typeof AntdAnchor>["affix"];

    return (
        <AntdAnchor
            items={normalizedItems}
            affix={resolvedAffix}
            bounds={bounds}
            direction={direction}
            offsetTop={offsetTop}
            replace={replace}
            showInkInFixed={showInkInFixed}
            onClick={(e: React.MouseEvent, link: { title: React.ReactNode; href: string }) => {
                resolvedOnClick?.(e, link);
                setProps?.({ clickedLink: link.href, n_clicks: (n_clicks || 0) + 1 });
            }}
            onChange={(currentActiveLink: string) => {
                if (currentActiveLink === activeLink) {
                    return;
                }
                resolvedOnChange?.(currentActiveLink);
                setProps?.({ activeLink: currentActiveLink, n_changes: (n_changes || 0) + 1 });
            }}
            getCurrentAnchor={resolvedGetCurrentAnchor}
            classNames={resolvedClassNames}
            styles={resolvedStyles}
            getContainer={
                targetContainer
                    ? () => (document.querySelector(targetContainer) as HTMLElement) || window
                    : () => window
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...cleanAntdProps(others as unknown as Record<string, unknown>)}
        />
    );
};

export default Anchor;
