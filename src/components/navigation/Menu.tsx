import React from "react";
import { Menu as AntdMenu } from "antd";
import { ItemType, MenuProps } from "props/menu";
import { renderDashComponents } from "dash-extensions-js";

/**
 * Menu
 */
const Menu = ({
    items,
    forceSubMenuRender = false,
    mode = "vertical",
    multiple = false,
    selectable = true,
    subMenuCloseDelay = 0.1,
    subMenuOpenDelay = 0,
    theme = "light",
    triggerSubMenuAction = "hover",
    inlineIndent = 24,
    loading_state,
    setProps, // eslint-disable-line @typescript-eslint/no-unused-vars
    ...others
}: MenuProps) => {

    const renderItems = [];

    function processItem(item: ItemType) {
        if (!item) return null;
        const processedItem = renderDashComponents(item, ["label", "title", "icon", "extra"]);
        if (processedItem.children) {
            processedItem.children = processedItem.children.map(processItem);
        }
        return processedItem;
    }

    if (Array.isArray(items)) {
        renderItems.push(...items.map(processItem));
    } else if (items) {
        renderItems.push(processItem(items));
    }

    return (
        <AntdMenu
            items={renderItems}
            forceSubMenuRender={forceSubMenuRender}
            mode={mode}
            multiple={multiple}
            selectable={selectable}
            subMenuCloseDelay={subMenuCloseDelay}
            subMenuOpenDelay={subMenuOpenDelay}
            theme={theme}
            triggerSubMenuAction={triggerSubMenuAction}
            inlineIndent={inlineIndent}
            data-dash-is-loading={(loading_state && loading_state.is_loading) || undefined}
            {...others}
        ></AntdMenu>
    );
};

export default Menu;
