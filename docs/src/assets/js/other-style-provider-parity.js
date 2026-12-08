(function () {
    const style = document.createElement("style");
    // One class is weaker than the generated button selector, but an unlayered rule wins over @layer.
    style.textContent = ".dac-other-layer-override { background: #087f5b; }";
    document.head.appendChild(style);
})();
