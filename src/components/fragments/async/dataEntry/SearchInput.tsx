import { useDashInputEvents } from "../../../../hooks/useDashInputEvents";
import React from "react";
import AntdInput from "antd/es/input";
import { SearchInputProps } from "props/shared/compound";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Input.Search */
const SearchInput = (props: SearchInputProps) => {
    const { loading_state } = props;
    const componentPath = getContextPath();

    return (
        <AntdInput.Search
            {...(resolveAntdProps(props as unknown as Record<string, unknown>, componentPath) as React.ComponentProps<
                typeof AntdInput.Search
            >)}
            {...useDashInputEvents(props as unknown as Record<string, unknown>)}
            enterButton={
                typeof props.enterButton === "boolean"
                    ? props.enterButton
                    : renderDashSlotAtPath(props.enterButton, [...componentPath, "props", "enterButton"])
            }
            onSearch={(searchValue, _event, info) =>
                props.setProps?.({
                    searchValue,
                    searchSource: info?.source,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default SearchInput;
