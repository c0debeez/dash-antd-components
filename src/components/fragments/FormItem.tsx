import React from "react";
import AntdForm from "antd/es/form";
import { FormItemProps } from "props/dataEntry/FormItem";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getChildLayout, getContextPath, getLoadingState, stringifyId } from "utils/dash3";
import { FormFieldContext } from "utils/formField";

const BoundControl = React.forwardRef<
    { nativeElement: HTMLElement | null },
    { child: React.ReactElement; path: string; id?: string }
>(function BoundControl({ child, path, id, ...props }, ref) {
    React.useImperativeHandle(
        ref,
        () => ({
            get nativeElement() {
                return id ? document.getElementById(id) : null;
            },
        }),
        [id]
    );
    return <FormFieldContext.Provider value={{ path, props: { id, ...props } }}>{child}</FormFieldContext.Provider>;
});

/** A named Ant Design form field that binds its child to a Form value. */
const FormItem = (props: FormItemProps) => {
    const { children, loading_state, name } = props;
    const componentPath = getContextPath();
    const Component = AntdForm.Item as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    let field = children;
    if (name != null && React.isValidElement<{ componentPath?: unknown[] }>(children)) {
        const path = children.props.componentPath;
        const layout = Array.isArray(path) ? getChildLayout(children) : undefined;
        if (layout?.namespace === "dash_antd_components") {
            const id = (layout.props as { id?: unknown })?.id;
            // Dash may reuse the hydrated element even when Ant Design clones its wrapper.
            field = (
                <BoundControl
                    child={children}
                    path={JSON.stringify(path)}
                    id={id == null ? undefined : stringifyId(id)}
                />
            );
        }
    }

    return withDefaultConfigProvider(
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>, componentPath)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {field}
        </Component>
    );
};

export default FormItem;
