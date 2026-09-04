import React from "react";
import AntdInput from "antd/es/input";
import { SearchInputProps } from "props/shared/compound";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";

/** Input.Search */
const SearchInput = (props: SearchInputProps) => (
    <AntdInput.Search
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdInput.Search
        >)}
        {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
        onSearch={(searchValue, _event, info) =>
            props.setProps?.({
                searchValue,
                searchSource: info?.source,
            })
        }
    >
        {renderDashSlot(props.children)}
    </AntdInput.Search>
);

export default SearchInput;
