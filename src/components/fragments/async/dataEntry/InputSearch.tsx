import React from "react";
import AntdInput from "antd/es/input";
import { InputSearchProps } from "props/compound";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
/** Input.Search */
const InputSearch = (props: InputSearchProps) => (
    <AntdInput.Search
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdInput.Search
        >)}
        {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
        onSearch={(searchValue, _event, info) =>
            props.setProps?.({
                searchValue,
                searchSource: info?.source,
                n_searches: (props.n_searches || 0) + 1,
            })
        }
    >
        {renderDashSlot(props.children)}
    </AntdInput.Search>
);
export default InputSearch;
