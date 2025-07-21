import React from "react";
import { Anchor as AntdAnchor } from "antd";
import { AnchorProps } from "props/anchor";

/**
 * Anchor
 */
const Anchor = (props: AnchorProps) => {
    const {
        items,
        affix,
        direction,
        offsetTop,
        replace,
        showInkInFixed,
        targetContainer,
        loading_state,
        setProps,
        ...others
    } = props;

    return (
        <AntdAnchor
            items={items}
            affix={affix}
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

Anchor.defaultProps = {
    affix: true,
    bounds: 5,
    offsetTop: 0,
    showInkInFixed: false,
    direction: "vertical",
    replace: false,
};

export default Anchor;
