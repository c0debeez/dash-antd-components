import React from "react";
import AntdTag from "antd/es/tag";
import { TagProps } from "props/dataDisplay/Tag";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Tag */
const Tag = (props: TagProps) => {
    const { children, closeIcon, icon, loading_state, n_close, setProps } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.n_close;
    return (
        <AntdTag
            {...(resolved as React.ComponentProps<typeof AntdTag>)}
            icon={renderDashSlot(icon)}
            closeIcon={renderDashSlot(closeIcon)}
            onClose={() => setProps?.({ n_close: (n_close || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdTag>
    );
};

export default Tag;
