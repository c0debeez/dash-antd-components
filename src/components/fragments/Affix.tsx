import React from "react";
import AntdAffix from "antd/es/affix";
import { AffixProps } from "props/antd";
import { renderRefableChild, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Affix */
const Affix = (props: AffixProps) => {
    const { affixed, children, loading_state, n_changes, setProps, target } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdAffix as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            target={target ? () => document.querySelector(target) as HTMLElement | null : undefined}
            onChange={(nextAffixed?: boolean) =>
                setProps?.({ affixed: Boolean(nextAffixed), n_changes: (n_changes || 0) + 1 })
            }
            data-affixed={affixed || undefined}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </Component>
    );
};

export default Affix;
