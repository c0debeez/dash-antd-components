import { usePickerEvents } from "../../../../hooks/useDashInputEvents";
import React from "react";
import AntdCascader from "antd/es/cascader";
import type { DefaultOptionType } from "antd/es/cascader";
import { CascaderPanelProps } from "props/shared/compound";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type CascaderPanelAntdProps = React.ComponentProps<typeof AntdCascader.Panel>;
type CascaderPanelValue = (string | number | null)[] | (string | number | null)[][];
type CascaderPanelSelectedOptions = DefaultOptionType[] | DefaultOptionType[][];

/** Cascader.Panel */
const CascaderPanel = (props: CascaderPanelProps) => {
    const { loading_state, id, tabIndex, disabled, ...panelProps } = props;
    const { value, change, counters } = usePickerEvents(props);
    const onChange = (value: CascaderPanelValue, selectedOptions: CascaderPanelSelectedOptions) => {
        change(value, {
            selectedOptions: sanitizeForDash(selectedOptions),
        });
    };

    return (
        // rc-cascader's standalone panel does not forward keyboard or blur events.
        <div
            id={id}
            tabIndex={disabled ? undefined : (tabIndex ?? 0)}
            style={{ display: "inline-flex" }}
            onMouseDown={(event) => {
                // Option rows prevent the default focus change, even outside a popup.
                if (!disabled && event.button === 0) event.currentTarget.focus({ preventScroll: true });
            }}
            {...counters}
        >
            <AntdCascader.Panel
                {...(resolveAntdProps({ ...panelProps, disabled, value }) as CascaderPanelAntdProps)}
                onChange={onChange}
                data-dash-is-loading={getLoadingState(loading_state) || undefined}
            />
        </div>
    );
};

export default CascaderPanel;
