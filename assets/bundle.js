(function () {
    var dacfuncs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
    dacfuncs.button = dacfuncs.button || {};
    dacfuncs.theme = dacfuncs.theme || {};
    dacfuncs.datePicker = dacfuncs.datePicker || {};
    dacfuncs.wave = dacfuncs.wave || {};
    dacfuncs.layout = dacfuncs.layout || {};
    dacfuncs.search = dacfuncs.search || {};

    dacfuncs.layout.toggleSider = function () {
        var sider = document.getElementById("usage-sider");
        var collapsed = Boolean(sider && sider.classList.contains("ant-layout-sider-collapsed"));

        if (window.dash_clientside && window.dash_clientside.set_props) {
            window.dash_clientside.set_props("usage-sider", { collapsed: !collapsed });
        }
    };

    dacfuncs.search.input = function () {
        return document.querySelector("#usage-search-query input") || document.getElementById("usage-search-query");
    };

    dacfuncs.search.panel = function () {
        return document.getElementById("usage-search-results-panel");
    };

    dacfuncs.search.container = function () {
        return document.getElementById("usage-search-container");
    };

    dacfuncs.search.isMobile = function () {
        return window.matchMedia("(max-width: 767px)").matches;
    };

    dacfuncs.search.setMobileOpen = function (open) {
        var container = dacfuncs.search.container();
        var breadcrumb = document.getElementById("page-header");
        var trigger = document.getElementById("usage-search-button-mobile");
        if (dacfuncs.search.isMobile()) {
            if (container) {
                container.classList.toggle("hidden", !open);
            }
            if (breadcrumb) {
                breadcrumb.classList.toggle("hidden", open);
            }
        } else if (breadcrumb) {
            breadcrumb.classList.remove("hidden");
        }
        if (trigger) {
            trigger.setAttribute("aria-expanded", open ? "true" : "false");
        }
    };

    dacfuncs.search.setPanelHidden = function (hidden) {
        var panel = dacfuncs.search.panel();
        if (panel) {
            panel.hidden = hidden;
        }
        if (window.dash_clientside && window.dash_clientside.set_props) {
            window.dash_clientside.set_props("usage-search-results-panel", { hidden: hidden });
        }
    };

    dacfuncs.search.open = function () {
        if (dacfuncs.search.isMobile()) {
            dacfuncs.search.setMobileOpen(true);
        }
        var input = dacfuncs.search.input();
        if (!input) {
            return;
        }
        input.focus();
        input.select();
        window.__dashAntdSearchActiveIndex = 0;
        if (input.value.trim()) {
            dacfuncs.search.setPanelHidden(false);
            window.setTimeout(function () {
                dacfuncs.search.activate(0);
            }, 0);
        }
    };

    dacfuncs.search.close = function (blurInput) {
        dacfuncs.search.setPanelHidden(true);
        dacfuncs.search.setMobileOpen(false);
        window.__dashAntdSearchActiveIndex = 0;
        if (blurInput) {
            var input = dacfuncs.search.input();
            if (input) {
                input.blur();
            }
        }
    };

    dacfuncs.search.toggleMobile = function () {
        var trigger = document.getElementById("usage-search-button-mobile");
        if (trigger && trigger.getAttribute("aria-expanded") === "true") {
            dacfuncs.search.close(true);
            return;
        }
        dacfuncs.search.open();
    };

    dacfuncs.search.items = function () {
        return Array.from(
            document.querySelectorAll(
                "#usage-search-results .ant-menu-item:not(.ant-menu-item-disabled) [data-search-key]"
            )
        ).map(function (label) {
            return { key: label.getAttribute("data-search-key"), element: label.closest(".ant-menu-item") };
        });
    };

    dacfuncs.search.activate = function (index) {
        var items = dacfuncs.search.items().filter(function (item) {
            return item.element;
        });
        if (!items.length) {
            return;
        }
        var next = (index + items.length) % items.length;
        items.forEach(function (item) {
            item.element.classList.remove("ant-menu-item-active");
        });
        items[next].element.classList.add("ant-menu-item-active");
        window.__dashAntdSearchActiveIndex = next;
        window.dash_clientside.set_props("usage-search-results", {
            activeKey: items[next].key,
            selectedKeys: [items[next].key],
        });
        items[next].element.scrollIntoView({ block: "nearest" });
    };

    dacfuncs.search.move = function (offset) {
        var items = dacfuncs.search.items().filter(function (item) {
            return item.element;
        });
        if (!items.length) {
            return;
        }
        var current = Number(window.__dashAntdSearchActiveIndex || 0);
        var next = (current + offset + items.length) % items.length;
        dacfuncs.search.activate(next);
    };

    dacfuncs.search.select = function () {
        var items = dacfuncs.search.items().filter(function (item) {
            return item.element;
        });
        if (!items.length) {
            return;
        }
        var current = Math.min(Number(window.__dashAntdSearchActiveIndex || 0), items.length - 1);
        items[current].element.click();
    };

    if (!window.__dashAntdSearchShortcutBound) {
        window.__dashAntdSearchShortcutBound = true;
        window.addEventListener("focusin", function (event) {
            var input = dacfuncs.search.input();
            if (input && event.target === input && input.value.trim()) {
                dacfuncs.search.setPanelHidden(false);
            }
        });
        window.addEventListener("input", function (event) {
            var input = dacfuncs.search.input();
            if (!input || event.target !== input) {
                return;
            }
            window.__dashAntdSearchActiveIndex = 0;
            if (!input.value.trim()) {
                dacfuncs.search.close(false);
                return;
            }
            dacfuncs.search.setPanelHidden(true);
        });
        window.addEventListener("pointerdown", function (event) {
            var container = dacfuncs.search.container();
            var trigger = document.getElementById("usage-search-button-mobile");
            if (trigger && trigger.contains(event.target)) {
                return;
            }
            if (container && !container.contains(event.target)) {
                dacfuncs.search.close(false);
            }
        });
        window.addEventListener("click", function (event) {
            if (event.target.closest("#usage-search-results .ant-menu-item")) {
                window.setTimeout(function () {
                    dacfuncs.search.close(true);
                }, 0);
            }
        });
        window.addEventListener("resize", function () {
            var container = dacfuncs.search.container();
            var breadcrumb = document.getElementById("page-header");
            var trigger = document.getElementById("usage-search-button-mobile");
            if (!dacfuncs.search.isMobile()) {
                if (container) {
                    container.classList.add("hidden");
                }
                if (breadcrumb) {
                    breadcrumb.classList.remove("hidden");
                }
                if (trigger) {
                    trigger.setAttribute("aria-expanded", "false");
                }
            }
        });
        window.addEventListener("keydown", function (event) {
            if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
                event.preventDefault();
                dacfuncs.search.open();
                return;
            }
            var input = dacfuncs.search.input();
            var panel = dacfuncs.search.panel();
            if (!input || document.activeElement !== input || !panel || panel.hidden) {
                return;
            }
            if (event.key === "ArrowDown" || event.key === "ArrowUp") {
                event.preventDefault();
                dacfuncs.search.move(event.key === "ArrowDown" ? 1 : -1);
            } else if (event.key === "Enter") {
                event.preventDefault();
                dacfuncs.search.select();
            } else if (event.key === "Escape") {
                event.preventDefault();
                dacfuncs.search.close(true);
            }
        });
    }

    dacfuncs.button.safeNotify = function (payload, options) {
        var targetId = (options && options.targetId) || "usage-js-message";
        var message = (options && options.message) || "已安全执行 JS";
        var type = (options && options.type) || "success";
        var clicks = payload && payload.n_clicks ? payload.n_clicks : 0;

        if (window.dash_clientside && window.dash_clientside.set_props) {
            window.dash_clientside.set_props(targetId, {
                content: message + "（n_clicks=" + clicks + "）",
                type: type,
                messageKey: "button-safe-notify",
                n_messages: clicks,
            });
        }
    };

    dacfuncs.button.downloadText = function (payload, options) {
        var filename = (options && options.filename) || "dash-ant-design.txt";
        var content =
            (options && options.content) ||
            JSON.stringify({ id: payload && payload.id, n_clicks: payload && payload.n_clicks }, null, 2);
        var blob = new Blob([content], { type: "text/plain;charset=utf-8" });
        var url = window.URL.createObjectURL(blob);
        var anchor = document.createElement("a");

        anchor.href = url;
        anchor.download = filename;
        anchor.style.display = "none";
        document.body.appendChild(anchor);
        anchor.click();
        anchor.remove();
        window.setTimeout(function () {
            window.URL.revokeObjectURL(url);
        });
    };

    dacfuncs.button.showLoading = function (_payload, options) {
        var id = options && options.id;
        if (!id || !window.dash_clientside || !window.dash_clientside.set_props) {
            return;
        }

        window.dash_clientside.set_props(id, { loading: true });
        window.setTimeout(function () {
            window.dash_clientside.set_props(id, { loading: false });
        }, 3000);
    };

    dacfuncs.button.semanticStyles = function (info) {
        if (info && info.props && info.props.type === "primary") {
            return {
                root: { backgroundColor: "#171717" },
                content: { color: "#ffffff" },
            };
        }
        return {};
    };

    dacfuncs.anchor = dacfuncs.anchor || {};

    dacfuncs.anchor.preventNavigation = function (event) {
        event.preventDefault();
    };

    dacfuncs.anchor.firstItem = function (_activeLink, options) {
        return options.href;
    };

    dacfuncs.anchor.fixedHighlight = function (_activeLink, options) {
        return options.href;
    };

    dacfuncs.anchor.trackChange = function (link) {
        window.__dashAntdAnchorActiveLink = link;
    };

    dacfuncs.anchor.semanticStyles = function (info) {
        return {
            root: {
                backgroundColor: info.props.direction === "vertical" ? "rgba(255, 251, 230, 0.5)" : "transparent",
                minHeight: "100%",
            },
        };
    };

    dacfuncs.breadcrumb = dacfuncs.breadcrumb || {};

    dacfuncs.breadcrumb.semanticStyles = function (info) {
        var items = (info && info.props && info.props.items) || [];
        if (items.length > 2) {
            return {
                root: { border: "1px solid #F5EFFF", padding: 8, borderRadius: 4 },
                item: { color: "#8F87F1" },
            };
        }
        return {};
    };

    dacfuncs.dropdown = dacfuncs.dropdown || {};

    dacfuncs.dropdown.semanticStyles = function (info) {
        var trigger = (info && info.props && info.props.trigger) || [];
        if (trigger.includes("click")) {
            return {
                root: {
                    borderColor: "#1890ff",
                    borderRadius: 8,
                },
            };
        }
        return {};
    };

    dacfuncs.menu = dacfuncs.menu || {};

    dacfuncs.menu.semanticStyles = function (info) {
        var items = (info && info.props && info.props.items) || [];
        return {
            root: {
                backgroundColor: items.length > 1 ? "rgba(240, 249, 255, 0.6)" : "#ffffff",
            },
        };
    };

    dacfuncs.menu.popupRender = function (node, info) {
        var item = (info && info.item) || {};
        var children = React.Children.map(item.children, function (child) {
            if (!React.isValidElement(child)) {
                return null;
            }
            return React.createElement("div", { key: child.key, style: { minWidth: 0 } }, child);
        });
        return React.createElement(
            "div",
            {
                "data-menu-navigation-popup": true,
                className: "bg-white text-black/[0.88] dark:bg-[#1f1f1f] dark:text-white/[0.88]",
                style: {
                    display: "flex",
                    flexDirection: "column",
                    gap: 16,
                    minWidth: 480,
                    padding: 16,
                    borderRadius: 8,
                    boxShadow: "0 6px 16px 0 rgba(0, 0, 0, 0.08)",
                },
            },
            React.createElement(
                "h3",
                {
                    className: "border-b border-solid border-black/[0.06] text-inherit dark:border-white/[0.12]",
                    style: {
                        margin: 0,
                        paddingBottom: 8,
                        fontSize: 24,
                        fontWeight: 600,
                        lineHeight: 1.333,
                    },
                },
                item.title || item.label || "Menu"
            ),
            React.createElement(
                "div",
                {
                    "data-menu-navigation-grid": true,
                    style: {
                        display: "grid",
                        gridTemplateColumns: "repeat(2, minmax(0, 1fr))",
                        columnGap: 16,
                    },
                },
                children
            )
        );
    };

    dacfuncs.pagination = dacfuncs.pagination || {};

    dacfuncs.pagination.totalItems = function (total, _range, options) {
        return options.prefix + " " + total + " " + options.suffix;
    };

    dacfuncs.pagination.rangeItems = function (total, range, options) {
        return range[0] + "-" + range[1] + " / " + total + " " + options.suffix;
    };

    dacfuncs.pagination.itemRender = function (_page, type, originalElement, options) {
        if (type === "prev") {
            return React.createElement("a", null, options.previous);
        }
        if (type === "next") {
            return React.createElement("a", null, options.next);
        }
        return originalElement;
    };

    dacfuncs.pagination.semanticStyles = function (info) {
        if (info && info.props && info.props.size === "small") {
            return {
                item: {
                    backgroundColor: "rgba(200, 200, 200, 0.3)",
                    marginInlineEnd: 4,
                },
            };
        }
        return {};
    };

    dacfuncs.steps = dacfuncs.steps || {};

    dacfuncs.steps.customDot = function (dot, info, options, context) {
        var item = info && info.item ? info.item : {};
        var props = context && context.props ? context.props : {};
        var index = info && typeof info.index === "number" ? info.index : 0;
        var current = typeof props.current === "number" ? props.current : 0;
        var initial = typeof props.initial === "number" ? props.initial : 0;
        var stepIndex = initial + index;
        var status = item.status || (info && info.status);
        if (!status) {
            status =
                stepIndex < current
                    ? "finish"
                    : stepIndex === current
                        ? props.status || "process"
                        : "wait";
        }
        return React.createElement(
            context.components.Tooltip,
            {
                title: "step " + index + " status: " + status,
            },
            dot
        );
    };

    dacfuncs.steps.semanticStyles = function (info) {
        if (info && info.props && info.props.type === "navigation") {
            return {
                root: {
                    borderColor: "#1890ff",
                },
            };
        }
        return {};
    };

    dacfuncs.tabs = dacfuncs.tabs || {};

    dacfuncs.tabs.indicatorSize = function (origin, options) {
        return Math.max(origin - options.subtract, 0);
    };

    dacfuncs.tabs.stickyTabBar = function (props, DefaultTabBar, options, context) {
        return React.createElement(
            "div",
            {
                style: {
                    position: "sticky",
                    top: options.offsetTop,
                    bottom: options.offsetBottom,
                    zIndex: 1,
                },
            },
            React.createElement(
                DefaultTabBar,
                Object.assign({}, props, {
                    style: Object.assign({}, props.style, {
                        marginBottom: 0,
                        background: context.token.colorBgContainer,
                    }),
                })
            )
        );
    };

    dacfuncs.tabs.draggableTabBar = function (props, DefaultTabBar, options) {
        var Sortable = window.dash_antd_components.Sortable;
        return React.createElement(
            React.Fragment,
            { key: "tabs-draggable-" + options.keys.join("-") },
            React.createElement(
                DefaultTabBar,
                props,
                function (node) {
                    var tabKey = node.props["data-node-key"];
                    return React.createElement(
                        React.Fragment,
                        { key: tabKey },
                        React.createElement(
                            Sortable,
                            {
                                sortableId: options.idPrefix + tabKey,
                                index: options.keys.indexOf(tabKey),
                                group: options.group,
                                asChild: true,
                                className:
                                    "data-[dnd-state=dragging]:text-[var(--ant-color-primary)] " +
                                    "data-[dnd-state=dragging]:opacity-70",
                                style: {
                                    cursor: "move",
                                    touchAction: "none",
                                },
                            },
                            node
                        )
                    );
                }
            )
        );
    };

    dacfuncs.tabs.semanticStyles = function (info, options, context) {
        if (info && info.props && info.props.type === "card") {
            return {
                root: {
                    backgroundColor: context.token.colorFillQuaternary,
                    borderColor: context.token.colorBorder,
                },
                header: {
                    textAlign: "start",
                },
            };
        }
        return {};
    };

    dacfuncs.theme.toggleUsage = function (payload) {
        var isDark = Boolean(((payload && payload.n_clicks) || 0) % 2);
        document.documentElement.dataset.usageTheme = isDark ? "dark" : "light";
        var style = isDark
            ? {
                "--usage-bg": "#141414",
                "--usage-text": "rgba(255, 255, 255, 0.88)",
                "--usage-border": "#303030",
                "--usage-card-bg": "#1f1f1f",
                "--usage-preview-bg": "#262626",
                "--usage-code-bg": "#1f1f1f",
                "--usage-icon-invert": "1",
                backgroundColor: "var(--usage-bg)",
                color: "var(--usage-text)",
                minHeight: "100vh",
            }
            : {
                "--usage-bg": "#ffffff",
                "--usage-text": "rgba(0, 0, 0, 0.88)",
                "--usage-border": "#f0f0f0",
                "--usage-card-bg": "#ffffff",
                "--usage-preview-bg": "#fafafa",
                "--usage-code-bg": "#f5f5f5",
                "--usage-icon-invert": "0",
                backgroundColor: "var(--usage-bg)",
                color: "var(--usage-text)",
                minHeight: "100vh",
            };

        window.dash_clientside.set_props("usage-config-provider", {
            theme: {
                algorithm: isDark ? "dark" : "default",
            },
        });
        window.dash_clientside.set_props("usage-page", {
            style: style,
            className: "min-h-screen font-sans " + (isDark ? "usage-theme-dark" : "usage-theme-light"),
        });
        window.dash_clientside.set_props("usage-theme-toggle", {
            children: {
                props: { icon: isDark ? "MoonOutlined" : "SunOutlined" },
                type: "Icon",
                namespace: "dash_antd_components",
            },
        });
        window.dash_clientside.set_props("usage-theme-tooltip", {
            title: isDark ? "切换亮色主题" : "切换暗色主题",
        });
    };

    dacfuncs.datePicker.customFormat = function (value) {
        return "custom format: " + value.format("YYYY/MM/DD");
    };

    dacfuncs.datePicker.customWeekStartEndFormat = function (value) {
        return value.startOf("week").format("MM/DD") + " ~ " + value.endOf("week").format("MM/DD");
    };

    dacfuncs.datePicker.renderExtraFooter = function () {
        var ant = window.dash_antd_components;
        var preferences = null;
        try {
            preferences = JSON.parse(window.localStorage.getItem("usage-preferences") || "null");
        } catch (_error) {
            preferences = null;
        }
        return React.createElement(
            ant.Text,
            {
                type: "secondary"
            },
            preferences && preferences.locale === "en-us" ? "Extra footer content" : "额外的页脚内容"
        );
    };

    function createWaveHolder(node) {
        var borderWidth = window.getComputedStyle(node).borderWidth;
        var borderWidthNumber = Number.parseInt(borderWidth, 10) || 0;
        var holder = document.createElement("div");

        holder.className = "dash-ant-wave-inset-holder";
        holder.style.position = "absolute";
        holder.style.inset = "-" + borderWidthNumber + "px";
        holder.style.borderRadius = "inherit";
        holder.style.background = "transparent";
        holder.style.zIndex = "999";
        holder.style.pointerEvents = "none";
        holder.style.overflow = "hidden";
        node.appendChild(holder);

        return holder;
    }

    function createWaveDot(holder, color, left, top, size) {
        var dot = document.createElement("div");
        var dotSize = size || 0;

        dot.className = "dash-ant-wave-inset-dot";
        dot.style.position = "absolute";
        dot.style.insetInlineStart = left + "px";
        dot.style.top = top + "px";
        dot.style.width = dotSize + "px";
        dot.style.height = dotSize + "px";
        dot.style.borderRadius = "50%";
        dot.style.background = color;
        dot.style.transform = "translate3d(-50%, -50%, 0)";
        dot.style.transition = "all 1s ease-out";
        holder.appendChild(dot);

        return dot;
    }

    dacfuncs.wave.showInsetEffect = function (node, info) {
        if (!info || info.component !== "Button" || !info.event) {
            return;
        }

        var holder = createWaveHolder(node);
        var rect = holder.getBoundingClientRect();
        var left = info.event.clientX - rect.left;
        var top = info.event.clientY - rect.top;
        var dot = createWaveDot(holder, "rgba(255, 255, 255, 0.65)", left, top);
        var cleanup = function () {
            if (holder.isConnected) {
                holder.remove();
            }
        };

        window.requestAnimationFrame(function () {
            dot.ontransitionend = cleanup;
            dot.style.width = "200px";
            dot.style.height = "200px";
            dot.style.opacity = "0";
        });
        window.setTimeout(cleanup, 1200);
    };

    dacfuncs.wave.showShakeEffect = function (node, info) {
        if (!info || info.component !== "Button") {
            return;
        }

        var sequence = [0, -15, 15, -5, 5, 0];
        var interval = 10;
        var steps = 0;
        var frameKey = "__dashAntdShakeWaveFrame";

        var loop = function () {
            window.cancelAnimationFrame(node[frameKey]);
            node[frameKey] = window.requestAnimationFrame(function () {
                var currentStep = Math.floor(steps / interval);
                var current = sequence[currentStep];
                var next = sequence[currentStep + 1];

                if (next === undefined || next === null) {
                    node.style.transform = "";
                    node.style.transition = "";
                    delete node[frameKey];
                    return;
                }

                var angle = current + ((next - current) / interval) * (steps % interval);
                node.style.transform = "rotate(" + angle + "deg)";
                node.style.transition = "none";
                steps += 1;
                loop();
            });
        };

        loop();
    };

    dacfuncs.typography = dacfuncs.typography || {};

    dacfuncs.typography.updateText = function (value, options) {
        if (options && options.id && window.dash_clientside && window.dash_clientside.set_props) {
            window.dash_clientside.set_props(options.id, { children: value });
        }
    };

    dacfuncs.typography.requestCopyText = function () {
        return new Promise(function (resolve) {
            window.setTimeout(function () {
                resolve("Request text");
            }, 500);
        });
    };

    dacfuncs.typography.syncExpanded = function (_event, info, options) {
        if (info && options && options.id && window.dash_clientside && window.dash_clientside.set_props) {
            window.dash_clientside.set_props(options.id, { checked: info.expanded });
        }
    };

    dacfuncs.divider = dacfuncs.divider || {};

    dacfuncs.divider.classNames = function (info) {
        if (info && info.props && info.props.titlePlacement === "start") {
            return { root: "!border-blue-500" };
        }
        return { root: "!border-slate-400" };
    };

    dacfuncs.divider.styles = function (info) {
        if (info && info.props && info.props.size === "small") {
            return { root: { opacity: 0.6, cursor: "default" } };
        }
        return { root: { backgroundColor: "#fafafa", borderColor: "#d9d9d9" } };
    };

    dacfuncs.masonry = dacfuncs.masonry || {};

    dacfuncs.masonry.renderCard = function (item) {
        var ant = window.dash_antd_components;

        return React.createElement(
            ant.Card,
            {
                size: "small",
                style: { height: item.data },
            },
            item.index + 1
        );
    };

    dacfuncs.masonry.renderImage = function (item) {
        return React.createElement("img", {
            src: item.data + "?w=523&auto=format",
            alt: "sample",
            style: { width: "100%" },
        });
    };

    dacfuncs.masonry.removeItem = function (_event, options) {
        if (!window.dash_clientside || !window.dash_clientside.set_props) {
            return;
        }
        window.dash_clientside.set_props("masonry-remove-item", {
            data: { key: options.key, timestamp: Date.now() },
        });
    };

    dacfuncs.masonry.semanticStyles = function (info) {
        return {
            root: {
                border: info.props.columns > 2 ? "2px solid #1890ff" : "2px solid #52c41a",
                padding: 20,
                height: 280,
                backgroundColor: "rgba(240,248,255,.6)",
            },
            item: {
                boxShadow: "0 2px 8px rgba(0,0,0,.1)",
                border: "1px solid #1890ff",
            },
        };
    };

    dacfuncs.space = dacfuncs.space || {};

    dacfuncs.space.semanticClassNames = function (info) {
        return {
            root: info.props.orientation === "vertical" ? "space-vertical" : "space-horizontal",
        };
    };

    dacfuncs.space.semanticStyles = function (info) {
        return {
            root: {
                backgroundColor: info.props.size === "large" ? "rgba(22,119,255,.08)" : "rgba(250,140,22,.08)",
                border: "1px solid #1677ff",
                padding: 8,
            },
        };
    };

    dacfuncs.splitter = dacfuncs.splitter || {};

    dacfuncs.splitter.semanticStyles = function (info) {
        return info.props.orientation === "horizontal"
            ? { root: { border: "2px dashed #1677ff", marginBottom: 10 } }
            : {};
    };

    dacfuncs.markdown = dacfuncs.markdown || {};

    dacfuncs.markdown.incompleteImage = function () {
        var ant = window.dash_antd_components;
        return React.createElement(ant.SkeletonImage, {
            active: true,
            style: { width: 60, height: 60 },
        });
    };

    dacfuncs.markdown.incompleteLink = function (props) {
        var raw = decodeURIComponent(String(props["data-raw"] || ""));
        var match = raw.match(/^\[([^\]]*)\]/);
        return React.createElement(
            "a",
            { href: "#", style: { pointerEvents: "none" } },
            match ? match[1] : raw.slice(1)
        );
    };

    dacfuncs.markdown.incompleteTable = function () {
        var ant = window.dash_antd_components;
        return React.createElement(ant.SkeletonNode, { active: true, style: { width: 160 } });
    };

    dacfuncs.markdown.incompleteHtml = function () {
        var ant = window.dash_antd_components;
        return React.createElement(ant.SkeletonNode, {
            active: true,
            style: { width: 320, height: 96 },
        });
    };

    dacfuncs.markdown.incompleteEmphasis = function (props) {
        var raw = decodeURIComponent(String(props["data-raw"] || ""));
        var match = raw.match(/^([*_]{1,3})([^*_]*)/);
        if (!match || !match[2]) {
            return null;
        }
        if (match[1].length === 1) {
            return React.createElement("em", null, match[2]);
        }
        if (match[1].length === 2) {
            return React.createElement("strong", null, match[2]);
        }
        return React.createElement("em", null, React.createElement("strong", null, match[2]));
    };

    dacfuncs.markdown.incompleteInlineCode = function (props) {
        var raw = decodeURIComponent(String(props["data-raw"] || ""));
        return raw ? React.createElement("code", { className: "inline-code" }, raw.slice(1)) : null;
    };

    dacfuncs.markdown.welcome = function (props) {
        var ant = window.dash_antd_components;
        return React.createElement(
            ant.Card,
            { size: "small", title: props.title },
            React.createElement(
                ant.Flex,
                { align: "center", gap: "small" },
                React.createElement("img", {
                    src: props["data-icon"],
                    alt: "",
                    style: { width: 40, height: 40, flexShrink: 0 },
                }),
                props["data-description"]
            )
        );
    };

    dacfuncs.skeleton = dacfuncs.skeleton || {};

    dacfuncs.skeleton.semanticStyles = function (info) {
        if (info && info.props && info.props.active) {
            return {
                root: {
                    border: "1px solid var(--ant-color-primary-border)",
                    borderRadius: "var(--ant-border-radius)",
                    padding: 16,
                },
                avatar: { backgroundColor: "var(--ant-color-primary-bg)" },
            };
        }
        return {};
    };
})();
