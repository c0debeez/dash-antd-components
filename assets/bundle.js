(function () {
    var funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
    funcs.button = funcs.button || {};
    funcs.masonry = funcs.masonry || {};
    funcs.forms = funcs.forms || {};
    funcs.theme = funcs.theme || {};
    funcs.table = funcs.table || {};
    funcs.typography = funcs.typography || {};
    funcs.datePicker = funcs.datePicker || {};
    funcs.wave = funcs.wave || {};

    funcs.button.safeNotify = function (payload, options) {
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

    funcs.button.downloadText = function (payload, options) {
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

    funcs.button.showLoading = function (_payload, options) {
        var id = options && options.id;
        if (!id || !window.dash_clientside || !window.dash_clientside.set_props) {
            return;
        }

        window.dash_clientside.set_props(id, { loading: true });
        window.setTimeout(function () {
            window.dash_clientside.set_props(id, { loading: false });
        }, 3000);
    };

    funcs.button.semanticStyles = function (info) {
        if (info && info.props && info.props.type === "primary") {
            return {
                root: { backgroundColor: "#171717" },
                content: { color: "#ffffff" },
            };
        }
        return {};
    };

    funcs.theme.toggleUsage = function (payload) {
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
            theme: { algorithm: isDark ? "dark" : "default" },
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

    funcs.typography.requestCopyText = function () {
        return new Promise(function (resolve) {
            window.setTimeout(function () {
                resolve("Request text");
            }, 500);
        });
    };

    funcs.typography.renderExpandSymbol = function (expanded) {
        return expanded ? "收起" : "展开";
    };

    funcs.datePicker.customFormat = function (value) {
        return "custom format: " + value.format("YYYY/MM/DD");
    };

    funcs.datePicker.customWeekStartEndFormat = function (value) {
        return value.startOf("week").format("MM/DD") + " ~ " + value.endOf("week").format("MM/DD");
    };

    funcs.datePicker.renderExtraFooter = function () {
        var ant = window.dash_antd_components;
        return React.createElement(
            ant.Text,
            {
                type: "secondary",
                setProps: function () {},
            },
            "额外的页脚内容"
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

    funcs.wave.showInsetEffect = function (node, info) {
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

    funcs.wave.showShakeEffect = function (node, info) {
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

    funcs.masonry.stylesByColumns = function (info) {
        var props = (info && info.props) || {};
        var columns = props.columns;
        return {
            root: {
                border: "2px solid " + (typeof columns === "number" && columns > 2 ? "#1890ff" : "#52c41a"),
                borderRadius: 12,
                padding: 20,
                height: 280,
                backgroundColor: "rgba(240,248,255,.6)",
            },
            item: {
                boxShadow: "0 2px 8px rgba(0,0,0,0.1)",
                border: "1px solid #1890ff",
                transform: "scale(0.98)",
                transition: "transform 0.2s ease",
            },
        };
    };

    funcs.table.compareName = function (left, right) {
        return String(left.name || "").localeCompare(String(right.name || ""), "zh-CN");
    };

    funcs.table.filterAddress = function (value, record) {
        return String(record.address || "").indexOf(String(value)) === 0;
    };

    funcs.forms.renderUsers = function (fields, operation, meta) {
        var dac = window.dash_antd_components;
        var rows = fields.map(function (field) {
            return React.createElement(
                dac.Space,
                { key: field.key, align: "baseline", className: "mb-2" },
                React.createElement(
                    dac.FormItem,
                    { name: [field.name, "name"], rules: [{ required: true, message: "请输入姓名" }] },
                    React.createElement(dac.Input, { placeholder: "姓名" })
                ),
                React.createElement(
                    dac.Button,
                    {
                        danger: true,
                        onClick: function () {
                            operation.remove(field.name);
                        },
                    },
                    "删除"
                )
            );
        });
        rows.push(
            React.createElement(
                dac.Button,
                {
                    key: "add",
                    type: "dashed",
                    onClick: function () {
                        operation.add({ name: "" });
                    },
                },
                "添加用户"
            )
        );
        if (meta.errors && meta.errors.length) {
            rows.push(React.createElement(dac.FormErrorList, { key: "errors", errors: meta.errors }));
        }
        return React.createElement(dac.Space, { orientation: "vertical" }, rows);
    };
})();
