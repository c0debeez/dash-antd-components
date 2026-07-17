import React from "react";
import AntdCard from "antd/es/card";
import { CardProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Card */
const Card = (props: CardProps) => {
    const {
        actions,
        activeTabKey,
        children,
        cover,
        extra,
        loading_state,
        n_tab_changes,
        setProps,
        tabBarExtraContent,
        title,
    } = props;
    const Component = AntdCard as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            actions={React.Children.toArray(renderDashSlot(actions))}
            activeTabKey={activeTabKey}
            cover={renderDashSlot(cover)}
            extra={renderDashSlot(extra)}
            tabBarExtraContent={renderDashSlot(tabBarExtraContent)}
            title={renderDashSlot(title)}
            onTabChange={(nextActiveTabKey: string) =>
                setProps?.({ activeTabKey: nextActiveTabKey, n_tab_changes: (n_tab_changes || 0) + 1 })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Card;
