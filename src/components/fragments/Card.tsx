import React from "react";
import AntdCard from "antd/es/card";
import { CardProps } from "props/dataDisplay/Card";
import { normalizeItemSlots, renderDashSlot, renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Card */
const Card = (props: CardProps) => {
    const { actions, activeTabKey, children, cover, extra, loading_state, setProps, tabBarExtraContent, title } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>, componentPath);
    const tabList = normalizeItemSlots(
        resolved.tabList,
        ["label", "tab", "icon", "children"],
        [...componentPath, "props", "tabList"]
    );
    const Component = AntdCard as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            actions={renderDashSlotAtPath(actions, [...componentPath, "props", "actions"]) as React.ReactNode[]}
            activeTabKey={activeTabKey}
            cover={renderDashSlotAtPath(cover, [...componentPath, "props", "cover"])}
            extra={renderDashSlotAtPath(extra, [...componentPath, "props", "extra"])}
            tabList={tabList}
            tabBarExtraContent={renderDashSlotAtPath(tabBarExtraContent, [
                ...componentPath,
                "props",
                "tabBarExtraContent",
            ])}
            title={renderDashSlotAtPath(title, [...componentPath, "props", "title"])}
            onTabChange={(nextActiveTabKey: string) => setProps?.({ activeTabKey: nextActiveTabKey })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Card;
