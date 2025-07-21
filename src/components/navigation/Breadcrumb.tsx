import * as React from "react";
import { Breadcrumb as AntdBreadcrumb } from "antd";
import { DropdownProps } from "antd/es/dropdown";
import { BreadcrumbItemType, BreadcrumbProps, BreadcrumbSeparatorType, MenuItem } from "props/breadcrumb";
import { MenuProps } from "props/menu";
import { AlignType } from "props/dropdown";
import { renderDashComponents } from "dash-extensions-js";

/**
 * Breadcrumb
 */
const Breadcrumb = (props: BreadcrumbProps) => {
    const { items, separator, params, loading_state, setProps, ...others } = props; // eslint-disable-line @typescript-eslint/no-unused-vars
    const renderItems = [];

    function processMenu(menu: Omit<MenuProps, "items"> & { items?: MenuItem[] }) {
        if (!menu) return null;
        return {
            ...menu,
            items: menu.items
                ? menu.items.map((menuItem: MenuItem) => renderDashComponents(menuItem, ["title", "label"]))
                : null,
            overflowedIndicator: menu.overflowedIndicator
                ? renderDashComponents(menu.overflowedIndicator, ["children"])
                : null,
        };
    }

    function processDropdownProps(
        dropdownProps: Omit<DropdownProps, "menu" | "align"> & { menu?: MenuProps } & {
            align?: AlignType;
        }
    ) {
        if (!dropdownProps) return null;
        return {
            ...dropdownProps,
            children: dropdownProps.children ? renderDashComponents(dropdownProps.children, ["children"]) : null,
            menu: dropdownProps.menu
                ? {
                      ...dropdownProps.menu,
                      overflowedIndicator: dropdownProps.menu.overflowedIndicator
                          ? renderDashComponents(dropdownProps.menu.overflowedIndicator, ["children"])
                          : null,
                  }
                : null,
        };
    }

    function processItem(item: BreadcrumbItemType | BreadcrumbSeparatorType) {
        const processedItem = renderDashComponents(item, ["title", "separator"]);
        if ("menu" in item && item.menu) {
            processedItem.menu = processMenu(item.menu);
        }
        if ("dropdownProps" in item && item.dropdownProps) {
            processedItem.dropdownProps = processDropdownProps(item.dropdownProps);
        }
        return processedItem;
    }

    if (Array.isArray(items)) {
        items.forEach((item) => {
            renderItems.push(processItem(item));
        });
    } else if (items) {
        renderItems.push(processItem(items as BreadcrumbItemType | BreadcrumbSeparatorType));
    }

    return (
        <AntdBreadcrumb
            items={renderItems}
            separator={separator}
            params={params}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        />
    );
};

Breadcrumb.defaultProps = {
    separator: "/",
};

export default Breadcrumb;
