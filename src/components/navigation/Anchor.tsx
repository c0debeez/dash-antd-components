import React from "react";
import { Anchor as AntdAnchor } from "antd";
import { AnchorProps } from "props/anchor";

/**
 * Anchor
 */
const Anchor = ({
    items,
    affix = true,
    direction = "vertical",
    offsetTop = 0,
    bounds = 5,
    replace = false,
    showInkInFixed = false,
    targetContainer,
    loading_state,
    setProps,
    ...others
}: AnchorProps) => {
    return (
        <AntdAnchor
            items={items}
            affix={affix}
            bounds={bounds}
            direction={direction}
            offsetTop={offsetTop}
            replace={replace}
            showInkInFixed={showInkInFixed}
            onClick={(e: React.MouseEvent, link: { title: React.ReactNode; href: string }) => {
                setProps({ clickedLink: link });
            }}
            getContainer={
                targetContainer
                    ? () => (document.querySelector(targetContainer) as HTMLElement) || window
                    : () => window
            }
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        />
    );
};

export default Anchor;
