import React from "react";
import AntdAnchor from "antd/es/anchor";
import { AnchorProps } from "props/anchor";
import { normalizeItemSlots } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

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
    n_clicks,
    n_changes,
    activeLink,
    clickedLink,
    loading_state,
    setProps,
    ...others
}: AnchorProps) => {
    void activeLink;
    void clickedLink;

    const componentPath = getContextPath();
    const normalizedItems = normalizeItemSlots(items, ["title"], [...componentPath, "props", "items"]);

    return (
        <AntdAnchor
            items={normalizedItems}
            affix={affix}
            bounds={bounds}
            direction={direction}
            offsetTop={offsetTop}
            replace={replace}
            showInkInFixed={showInkInFixed}
            onClick={(e: React.MouseEvent, link: { title: React.ReactNode; href: string }) => {
                setProps?.({ clickedLink: link.href, n_clicks: (n_clicks || 0) + 1 });
            }}
            onChange={(activeLink: string) => setProps?.({ activeLink, n_changes: (n_changes || 0) + 1 })}
            getContainer={
                targetContainer
                    ? () => (document.querySelector(targetContainer) as HTMLElement) || window
                    : () => window
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...others}
        />
    );
};

export default Anchor;
