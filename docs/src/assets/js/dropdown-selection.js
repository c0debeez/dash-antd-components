(() => {
    const paragraph = () => document.getElementById("dropdown-selection-text");

    function close(text) {
        if (!text?.dataset.selectedText) return;
        delete text.dataset.selectedText;
        window.dash_clientside.set_props("dropdown-selection-menu", { open: false });
    }

    document.addEventListener("pointerdown", (event) => {
        if (!event.target.closest(".dropdown-selection-popup")) close(paragraph());
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") close(paragraph());
    });
    document.addEventListener("pointerup", (event) => {
        const text = paragraph();
        if (!text?.contains(event.target) || event.button !== 0) return;
        requestAnimationFrame(() => {
            if (!text.isConnected) return;
            const selection = window.getSelection();
            const value = selection?.toString().trim();
            const range = selection?.rangeCount && selection.getRangeAt(0);
            if (!value || !range || !text.contains(range.commonAncestorContainer)) return close(text);
            const rect = range.getBoundingClientRect();
            if (!rect.width || !rect.height) return close(text);
            const anchor = document.getElementById("dropdown-selection-anchor");
            anchor.style.left = `${rect.left + rect.width / 2}px`;
            anchor.style.top = `${rect.bottom + 4}px`;
            text.dataset.selectedText = value;
            window.dash_clientside.set_props("dropdown-selection-menu", { open: true });
        });
    });

    const client = (window.dash_clientside ||= {});
    client.dropdownSelection = {
        applyAction(clicks, key, menu) {
            const text = paragraph();
            const value = text?.dataset.selectedText;
            const item = menu.items.find((option) => option.key === key);
            if (!value || !item) return [client.no_update, client.no_update];
            window.getSelection()?.removeAllRanges();
            close(text);
            return [`${item.label}: ${value}`, clicks];
        },
    };
})();
