import React from "react";
import AntdEmpty from "antd/es/empty";
import { EmptyProps } from "props/dataDisplay/Empty";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Empty */
const Empty = (props: EmptyProps) => {
    const { children, description, image, loading_state } = props;
    const Component = AntdEmpty as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            description={renderDashSlot(description)}
            image={
                image === "simple"
                    ? AntdEmpty.PRESENTED_IMAGE_SIMPLE
                    : image === "default"
                      ? AntdEmpty.PRESENTED_IMAGE_DEFAULT
                      : renderDashSlot(image)
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Empty;
