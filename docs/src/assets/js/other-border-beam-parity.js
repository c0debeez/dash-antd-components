(function () {
    const style = document.createElement("style");
    style.textContent = `
        #border-beam-hover-host, #border-beam-line-width-host {
            border-radius: 8px;
        }
        .dac-other-beam-hover {
            opacity: 0;
            transition: opacity var(--ant-motion-duration-mid, 0.2s);
        }
        .dac-other-beam-hover::before {
            animation-play-state: paused;
        }
        #border-beam-hover-host:hover > .dac-other-beam-hover {
            opacity: 1;
        }
        #border-beam-hover-host:hover > .dac-other-beam-hover::before {
            animation-play-state: running;
        }
        #border-beam-line-width-host {
            border: 3px solid var(--ant-color-border, #d9d9d9);
        }
    `;
    document.head.appendChild(style);
})();
