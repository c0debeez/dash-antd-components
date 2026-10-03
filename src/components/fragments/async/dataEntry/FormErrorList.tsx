import React, { useContext, useMemo } from "react";
import AntdErrorList from "antd/es/form/ErrorList";
import { ConfigContext } from "antd/es/config-provider";
import { FormItemPrefixContext } from "antd/es/form/context";
import { FormErrorListProps } from "props/shared/compound";
import { resolveAntdProps } from "utils/antd";

/** Form.ErrorList */
const FormErrorList = (props: FormErrorListProps) => {
    const inheritedContext = useContext(FormItemPrefixContext);
    const { getPrefixCls } = useContext(ConfigContext);
    // Form.List normally supplies this context; Python callback-driven lists do not.
    const context = useMemo(
        () => ({
            ...inheritedContext,
            prefixCls: inheritedContext.prefixCls || getPrefixCls("form"),
        }),
        [inheritedContext, getPrefixCls]
    );

    return (
        <FormItemPrefixContext.Provider value={context}>
            <AntdErrorList
                {...resolveAntdProps(props as unknown as Record<string, unknown>)}
                onVisibleChanged={(visible) => props.setProps?.({ visible })}
            />
        </FormItemPrefixContext.Provider>
    );
};

export default FormErrorList;
