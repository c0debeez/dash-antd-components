import React from "react";
import AntdInput from "antd/es/input";
import { SearchInputProps } from "props/shared/compound";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Input.Search */
const SearchInput = (props: SearchInputProps) => {
    const { children, loading_state } = props;

    return (
        <AntdInput.Search
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdInput.Search
            >)}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
            enterButton={typeof props.enterButton === "boolean" ? props.enterButton : renderDashSlot(props.enterButton)}
            onSearch={(searchValue, _event, info) =>
                props.setProps?.({
                    searchValue,
                    searchSource: info?.source,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdInput.Search>
    );
};

export default SearchInput;
