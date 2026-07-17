import React from "react";
import AntdTag from "antd/es/tag";
import { TagProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Tag */
const Tag = (props: TagProps) => {
    const { children, closeIcon, icon, loading_state, n_closes, setProps } = props;
    return (
        <AntdTag
            {...(cleanAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<typeof AntdTag>)}
            icon={renderDashSlot(icon)}
            closeIcon={renderDashSlot(closeIcon)}
            onClose={() => setProps?.({ n_closes: (n_closes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdTag>
    );
};

export default Tag;
