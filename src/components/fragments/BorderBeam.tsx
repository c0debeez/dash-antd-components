import React, { forwardRef, useImperativeHandle } from "react";
import AntdBorderBeam from "antd/es/border-beam";
import { BorderBeamProps } from "props/other";
import { resolveAntdProps } from "utils/antd";

export interface BorderBeamRuntimeProps extends BorderBeamProps {
    host: HTMLDivElement;
}

// Ant Design portals the effect into its child's DOM ref; the host is owned by the public wrapper.
const BorderBeamTarget = forwardRef<HTMLDivElement, { host: HTMLDivElement }>(({ host }, ref) => {
    useImperativeHandle(ref, () => host, [host]);
    return null;
});
BorderBeamTarget.displayName = "BorderBeamTarget";

/** BorderBeam */
const BorderBeam = ({ host, ...props }: BorderBeamRuntimeProps) => {
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdBorderBeam as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component {...resolved}>
            <BorderBeamTarget host={host} />
        </Component>
    );
};

export default BorderBeam;
