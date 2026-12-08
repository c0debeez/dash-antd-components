(() => {
    const client = window.dash_clientside = window.dash_clientside || {};

    function editTabs(action, targetKey, items, activeKey, labels) {
        const skip = client.no_update;
        if (action === "add") {
            const keys = new Set(items.map(item => item.key));
            let next = 1;
            while (keys.has("new-tab-" + next)) next += 1;
            const key = "new-tab-" + next;
            return [[...items, {key, ...labels}], key];
        }
        if (action === "remove") {
            const index = items.findIndex(item => item.key === targetKey && item.closable !== false);
            if (index < 0) return [skip, skip];
            const remaining = items.filter((_, itemIndex) => itemIndex !== index);
            const nextActive = targetKey === activeKey
                ? remaining[Math.max(index - 1, 0)]?.key ?? null : activeKey;
            return [remaining, nextActive];
        }
        return [skip, skip];
    }

    client.navigationParityTabs = {
        edit(count, action, targetKey, items, activeKey, labels) {
            return editTabs(count ? action : null, targetKey, items, activeKey, labels);
        },
        editWithButton(count, clicks, action, targetKey, items, activeKey, labels) {
            const externalAdd = client.callback_context.triggered[0]?.prop_id.endsWith(".n_clicks");
            return editTabs(externalAdd ? (clicks ? "add" : null) : (count ? action : null), targetKey, items, activeKey, labels);
        },
    };
})();
