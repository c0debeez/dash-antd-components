import React from "react";
import AntdAnchor from "antd/es/anchor";
import { AnchorProps } from "props/navigation/Anchor";
import { cleanAntdProps, normalizeItemSlots } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useAnchorHashNavigation } from "./anchorHashNavigation";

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
    targetOffset,
    getCurrentAnchor,
    classNames,
    styles,
    n_clicks,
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
    const resolvedClassNames = resolveProp(classNames, functionContext) as React.ComponentProps<
        typeof AntdAnchor
    >["classNames"];
    const resolvedStyles = resolveProp(styles, functionContext) as React.ComponentProps<typeof AntdAnchor>["styles"];
    const resolvedAffix = resolveProp(affix, functionContext) as React.ComponentProps<typeof AntdAnchor>["affix"];
    const { lockedHref, navigateToHash } = useAnchorHashNavigation({
        items,
        offsetTop,
        targetContainer,
        targetOffset,
    });
    const effectiveGetCurrentAnchor =
        lockedHref || resolvedGetCurrentAnchor
            ? (currentActiveLink: string) =>
                  resolvedGetCurrentAnchor?.(currentActiveLink) || lockedHref || currentActiveLink
            : undefined;

    return (
        <AntdAnchor
            items={normalizedItems}
            affix={resolvedAffix}
            bounds={bounds}
            direction={direction}
            offsetTop={offsetTop}
            targetOffset={targetOffset}
            replace={replace}
            showInkInFixed={showInkInFixed}
            onClick={(e: React.MouseEvent, link: { title: React.ReactNode; href: string }) => {
                if (!e.defaultPrevented) navigateToHash(link.href);
                setProps?.({ clickedLink: link.href, n_clicks: (n_clicks || 0) + 1 });
            }}
            onChange={(currentActiveLink: string) => {
                if (currentActiveLink === activeLink) {
                    return;
                }
                setProps?.({ activeLink: currentActiveLink });
            }}
            getCurrentAnchor={effectiveGetCurrentAnchor}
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
