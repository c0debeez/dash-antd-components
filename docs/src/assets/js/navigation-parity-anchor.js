(() => {
    // A custom click handler can suppress history updates without suppressing Dash state.
    document.addEventListener("click", (event) => {
        if (event.target.closest?.("#anchor-click-scope .ant-anchor a[href^='#']")) {
            event.preventDefault();
        }
    }, true);

    let header = null;
    let lastHeight = null;
    const resize = new ResizeObserver(() => {
        if (!header?.isConnected) return;
        const height = header.clientHeight;
        if (height !== lastHeight) {
            window.dash_clientside.set_props("anchor-offset-demo", { targetOffset: height });
            lastHeight = height;
        }
    });

    function observeHeader() {
        const next = document.getElementById("anchor-offset-header");
        if (next === header) return;
        resize.disconnect();
        header = next;
        lastHeight = null;
        if (header) resize.observe(header);
    }

    new MutationObserver(observeHeader).observe(document.documentElement, {
        childList: true,
        subtree: true,
    });
    observeHeader();
})();
