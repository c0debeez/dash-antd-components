/* BEGIN GENERATED DEMO FUNCTIONS */
// breadcrumb-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.breadcrumb = dacfuncs.breadcrumb || {};

dacfuncs.breadcrumb.stylesByItemCount = function (info) {
    if ((info.props.items || []).length <= 2) return {};
    return {
        root: {border: "1px solid #F5EFFF", padding: 8, borderRadius: 4},
        item: {color: "#8F87F1"}
    };
};
})();

// calendar-custom-header
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.customHeader = function (header) {
    var english = document.documentElement.lang === "en-us";
    var year = header.value.year();
    var month = header.value.month();
    var years = [];
    for (var value = year - 10; value < year + 10; value += 1) {
        years.push(React.createElement("option", { key: value, value: value }, value));
    }
    var months = [];
    for (var index = 0; index < 12; index += 1) {
        months.push(
            React.createElement(
                "option",
                { key: index, value: index },
                english ? new Intl.DateTimeFormat("en", { month: "short" }).format(new Date(2026, index, 1)) : (index + 1) + "月"
            )
        );
    }
    var controlStyle = {
        minHeight: 24,
        color: "var(--ant-color-text)",
        border: "1px solid var(--ant-color-border)",
        borderRadius: 4,
        background: "var(--ant-color-bg-container)"
    };
    return React.createElement(
        "div",
        { style: { padding: 8 } },
        React.createElement(
            "strong",
            { style: { display: "block", marginBottom: 8, color: "var(--ant-color-text)" } },
            english ? "Custom header" : "自定义头部"
        ),
        React.createElement(
            "div",
            { style: { display: "flex", gap: 8 } },
            React.createElement(
                "select",
                {
                    value: header.type,
                    style: controlStyle,
                    onChange: function (event) { header.onTypeChange(event.target.value); }
                },
                React.createElement("option", { value: "month" }, english ? "Month" : "月"),
                React.createElement("option", { value: "year" }, english ? "Year" : "年")
            ),
            React.createElement(
                "select",
                {
                    value: year,
                    style: controlStyle,
                    onChange: function (event) { header.onChange(header.value.clone().year(Number(event.target.value))); }
                },
                years
            ),
            React.createElement(
                "select",
                {
                    value: month,
                    style: controlStyle,
                    onChange: function (event) { header.onChange(header.value.clone().month(Number(event.target.value))); }
                },
                months
            )
        )
    );
};
})();

// calendar-event-range
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.eventRange = function (current, info, options) {
    if (!info || info.type !== "date") return null;
    var currentDate = current.format("YYYY-MM-DD");
    var events = (options && options.events || []).filter(function (event) {
        return currentDate >= event.start && currentDate <= event.end;
    });
    return React.createElement(
        "div",
        { style: { minHeight: "var(--ant-control-height)" } },
        React.createElement(
            "div",
            {
                style: {
                    display: "flex",
                    flexDirection: "column",
                    gap: "var(--ant-margin-xxs)",
                    marginTop: "var(--ant-margin-xxs)"
                }
            },
            events.map(function (event) {
                var starts = currentDate === event.start;
                var ends = currentDate === event.end;
                var single = starts && ends;
                var overlap = "calc(-1 * (var(--ant-padding-xs) + var(--ant-margin-xs) / 2))";
                return React.createElement(
                    "span",
                    {
                        key: event.key || event.title,
                        title: event.title,
                        style: {
                            display: "block",
                            height: "calc(var(--ant-control-height-sm) - var(--ant-margin-xxs))",
                            marginInlineStart: starts ? 0 : overlap,
                            marginInlineEnd: ends ? 0 : overlap,
                            paddingInlineStart: starts
                                ? "calc(var(--ant-padding-xxs) + var(--ant-padding-xxs))"
                                : 0,
                            overflow: "hidden",
                            color: "var(--ant-color-text-light-solid)",
                            fontSize: "var(--ant-font-size-sm)",
                            whiteSpace: "nowrap",
                            textOverflow: "ellipsis",
                            borderStartStartRadius: starts ? 999 : 0,
                            borderEndStartRadius: starts ? 999 : 0,
                            borderStartEndRadius: ends ? 999 : 0,
                            borderEndEndRadius: ends ? 999 : 0,
                            borderRadius: single ? 999 : undefined,
                            backgroundColor: event.color
                        }
                    },
                    starts ? event.title : ""
                );
            })
        )
    );
};
})();

// calendar-lunar
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayCalendar = dacfuncs.dataDisplayCalendar || {};

dacfuncs.dataDisplayCalendar.lunarCell = function (date, info, options) {
    if (info.type !== "date") return null;
    const iso = date.format("YYYY-MM-DD");
    const solarTerm = options.solarTerms[iso];
    const language = document.documentElement.lang.toLowerCase().startsWith("zh") ? "zh-CN" : "en-US";
    const formatter = new Intl.DateTimeFormat(language, {
        calendar: "chinese", timeZone: "Asia/Hong_Kong", month: "long", day: "numeric"
    });
    const parts = formatter.formatToParts(new Date(iso + "T12:00:00+08:00"));
    const lunar = parts.find(part => part.type === "day")?.value;
    const firstOfMonth = lunar === "1";
    const label = solarTerm || (firstOfMonth ? parts.find(part => part.type === "month")?.value : lunar);
    return React.createElement("div", {
        title: formatter.format(new Date(iso + "T12:00:00+08:00")),
        style: {fontSize: 11, color: "var(--ant-color-text-secondary)", lineHeight: 1.25}
    }, label);
};
})();

// calendar-notice
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.noticeCell = function (current, info, options) {
    var dac = window.dash_antd_components;
    if (!info) return null;
    if (info.type === "month") {
        var monthData = options.monthData || {};
        if (current.month() !== monthData.month) return null;
        return React.createElement(
            "div",
            { style: { fontSize: 28, textAlign: "center" } },
            React.createElement("section", { style: { fontSize: 28 } }, monthData.number),
            React.createElement("span", null, monthData.label)
        );
    }
    if (info.type !== "date") return info.originNode;
    var items = (options.notices || {})[current.date()] || [];
    return React.createElement(
        "ul",
        { style: { margin: 0, padding: 0, listStyle: "none" } },
        items.map(function (item, index) {
            return React.createElement(
                "li",
                { key: item.content || index },
                React.createElement(dac.Badge, {
                    status: item.type,
                    text: item.content,
                    style: {
                        width: "100%",
                        overflow: "hidden",
                        fontSize: 12,
                        whiteSpace: "nowrap",
                        textOverflow: "ellipsis"
                    }
                })
            );
        })
    );
};
})();

// calendar-valid-range
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.disableWeekends = function (current) {
    return current.day() === 0 || current.day() === 6;
};
})();

// chart-function-props
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.chart = dacfuncs.chart || {};

dacfuncs.chart.formatCurrency = function (value, options) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: options.currency,
        maximumFractionDigits: 0,
    }).format(value);
};
})();

// collapse-custom
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.collapse = dacfuncs.collapse || {};

dacfuncs.collapse.caretIcon = function (panelProps) {
    var dac = window.dash_antd_components;
    return React.createElement(dac.Icon, {
        icon: "caret-right",
        rotate: panelProps && panelProps.isActive ? 90 : 0
    });
};
})();

// date-picker-buddhist-era
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryDate = dacfuncs.dataEntryDate || {};

function DaySlider({panel, labels}) {
    const base = panel.value || panel.pickerValue || panel.pickerDate;
    const [offset, setOffset] = React.useState(null);
    if (!base) return null;
    const first = base.startOf("year");
    const day = first.add(offset ?? base.diff(first, "day"), "day");
    const {Button, Flex, Slider} = window.dash_antd_components;
    return React.createElement(Flex, {vertical: true, gap: "small", style: {width: 260, padding: 16}},
        React.createElement("label", {id: "date-entry-slider-label"}, labels.label),
        React.createElement(Slider, {
            min: 0, max: first.add(1, "year").diff(first, "day") - 1, value: day.diff(first, "day"),
            ariaLabelledByForHandle: "date-entry-slider-label",
            setProps: update => {
                if (update.value === undefined) return;
                setOffset(update.value);
                panel.onHover?.(first.add(update.value, "day"));
            },
        }),
        React.createElement("output", null, day.format("YYYY-MM-DD")),
        React.createElement(Button, {type: "primary", onClick: () => panel.onSelect(day)}, labels.confirm));
}

dacfuncs.dataEntryDate.buddhistDate = function (value) {
    return value.format("BBBB-MM-DD");
};

dacfuncs.dataEntryDate.buddhistTime = function (value) {
    return value.format("BBBB-MM-DD HH:mm:ss");
};
})();

// date-picker-custom-cells
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryDate = dacfuncs.dataEntryDate || {};

function DaySlider({panel, labels}) {
    const base = panel.value || panel.pickerValue || panel.pickerDate;
    const [offset, setOffset] = React.useState(null);
    if (!base) return null;
    const first = base.startOf("year");
    const day = first.add(offset ?? base.diff(first, "day"), "day");
    const {Button, Flex, Slider} = window.dash_antd_components;
    return React.createElement(Flex, {vertical: true, gap: "small", style: {width: 260, padding: 16}},
        React.createElement("label", {id: "date-entry-slider-label"}, labels.label),
        React.createElement(Slider, {
            min: 0, max: first.add(1, "year").diff(first, "day") - 1, value: day.diff(first, "day"),
            ariaLabelledByForHandle: "date-entry-slider-label",
            setProps: update => {
                if (update.value === undefined) return;
                setOffset(update.value);
                panel.onHover?.(first.add(update.value, "day"));
            },
        }),
        React.createElement("output", null, day.format("YYYY-MM-DD")),
        React.createElement(Button, {type: "primary", onClick: () => panel.onSelect(day)}, labels.confirm));
}

dacfuncs.dataEntryDate.cell = function (current, info) {
    const marked = (info.type === "date" && current.date() === 1) ||
        (info.type === "time" && info.subType === "minute" && Number(current) % 15 === 0);
    if (!marked) return info.originNode;
    return React.cloneElement(info.originNode, {style: {...info.originNode.props.style,
        outline: "1px solid var(--ant-color-primary, #1677ff)", outlineOffset: -2, borderRadius: 4}});
};
})();

// date-picker-custom-panel
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryDate = dacfuncs.dataEntryDate || {};

function DaySlider({panel, labels}) {
    const base = panel.value || panel.pickerValue || panel.pickerDate;
    const [offset, setOffset] = React.useState(null);
    if (!base) return null;
    const first = base.startOf("year");
    const day = first.add(offset ?? base.diff(first, "day"), "day");
    const {Button, Flex, Slider} = window.dash_antd_components;
    return React.createElement(Flex, {vertical: true, gap: "small", style: {width: 260, padding: 16}},
        React.createElement("label", {id: "date-entry-slider-label"}, labels.label),
        React.createElement(Slider, {
            min: 0, max: first.add(1, "year").diff(first, "day") - 1, value: day.diff(first, "day"),
            ariaLabelledByForHandle: "date-entry-slider-label",
            setProps: update => {
                if (update.value === undefined) return;
                setOffset(update.value);
                panel.onHover?.(first.add(update.value, "day"));
            },
        }),
        React.createElement("output", null, day.format("YYYY-MM-DD")),
        React.createElement(Button, {type: "primary", onClick: () => panel.onSelect(day)}, labels.confirm));
}

dacfuncs.dataEntryDate.daySlider = function (panel, labels) {
    return React.createElement(DaySlider, {panel, labels});
};
})();

// form-customized-control
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.priceRule = function (_, options) {
    return {
        validator: function (_, value) {
            return typeof value === "number" && Number.isFinite(value) && value > 0
                ? Promise.resolve()
                : Promise.reject(new Error(options.message));
        }
    };
};
})();

// form-dependencies
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.confirmPasswordRule = function (form, options) {
    return {
        validator: function (_, value) {
            if (!value || form.getFieldValue("password") === value) {
                return Promise.resolve();
            }
            return Promise.reject(new Error(options.message));
        }
    };
};
})();

// form-normalize
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.upperCase = function (value) {
    return typeof value === "string" ? value.toUpperCase() : value;
};
})();

// form-other-controls
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.normFile = function (event) {
    return Array.isArray(event) ? event : (event && event.fileList) || [];
};
// Keep this standalone demo local; configure action for a real upload service.

dacfuncs.form.keepFileLocal = function () { return false; };
})();

// form-register
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.agreementRule = function (_, options) {
    return {
        validator: function (_, value) {
            return value ? Promise.resolve() : Promise.reject(new Error(options.message));
        }
    };
};
})();

// form-value-props-normalize
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.timestampValueProps = function (value) {
    if (value == null || value === "") return { value: null };
    const date = new Date(Number(value));
    if (!Number.isFinite(date.getTime())) return { value: null };
    const pad = number => String(number).padStart(2, "0");
    return { value: `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` };
};

dacfuncs.form.dateTimestamp = function (value) {
    if (value == null || value === "") return null;
    // Dash DatePicker emits a date string; use local midnight, just like dayjs(value).
    const timestamp = new Date(`${value}T00:00:00`).getTime();
    return Number.isFinite(timestamp) ? String(timestamp) : null;
};
})();

// image-preview-content
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayImage = dacfuncs.dataDisplayImage || {};

dacfuncs.dataDisplayImage.videoPreview = function (origin, info, options) {
    return React.createElement("video", {
        src: options.src, controls: true, muted: true, playsInline: true,
        style: {width: "min(640px, 90vw)", maxHeight: "75vh", pointerEvents: "auto"}
    });
};

dacfuncs.dataDisplayImage.hideActions = function () {
    return null;
};
})();

// image-toolbar
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayImage = dacfuncs.dataDisplayImage || {};

dacfuncs.dataDisplayImage.downloadActions = function (origin, {image}) {
    const source = image?.url;
    if (!source) return origin;
    return React.createElement(
        "div", {style: {display: "flex", alignItems: "center", gap: 12}},
        origin,
        React.createElement("a", {
            href: source,
            download: source.split("/").pop(),
            style: {pointerEvents: "auto"}
        }, document.documentElement.lang.toLowerCase().startsWith("zh") ? "下载图片" : "Download image")
    );
};
})();

// input-advanced-count
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.input = dacfuncs.input || {};

dacfuncs.input.countStrategy = function (value) {
    return Array.from(value || "").length;
};

dacfuncs.input.countClip = function (value, config) {
    return Array.from(value || "").slice(0, config.max).join("");
};
})();

// input-number-formatter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.inputNumber = dacfuncs.inputNumber || {};

dacfuncs.inputNumber.currencyFormatter = function (value) {
    var parts = String(value == null ? "" : value).split(".");
    var integer = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
    return "$ " + integer + (parts[1] ? "." + parts[1] : "");
};

dacfuncs.inputNumber.currencyParser = function (value) {
    return String(value || "").replace(/\$\s?|,/g, "");
};

dacfuncs.inputNumber.percentFormatter = function (value) {
    return String(value == null ? "" : value) + "%";
};

dacfuncs.inputNumber.percentParser = function (value) {
    return String(value || "").replace("%", "");
};
})();

// input-otp
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.input = dacfuncs.input || {};

dacfuncs.input.otpUppercase = function (value) {
    return String(value || "").toUpperCase();
};

dacfuncs.input.otpSeparator = function (index) {
    return React.createElement(
        "span",
        { style: { color: index % 2 ? "var(--ant-color-error)" : "var(--ant-color-primary)" } },
        "—"
    );
};
})();

// listy-group
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.listy = dacfuncs.listy || {};

dacfuncs.listy.contactGroup = function(item) {
  return item.name.charAt(0).toUpperCase();
};

dacfuncs.listy.groupTitle = function(groupKey) {
  return groupKey;
};
})();

// listy-scroll-to
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayListy = dacfuncs.dataDisplayListy || {};

dacfuncs.dataDisplayListy.groupKey = function (item) {
    return item.group;
};

dacfuncs.dataDisplayListy.groupTitle = function (groupKey) {
    return groupKey;
};
})();

// mentions-form
(function () {
window.dashAntdFunctions = window.dashAntdFunctions || {};
window.dashAntdFunctions.mentions = window.dashAntdFunctions.mentions || {};

window.dashAntdFunctions.mentions.checkMentions = function (_rule, value) {
    var mentions = (value || "").match(/@[^\s@]+/g) || [];
    if (mentions.length >= 2) {
        return Promise.resolve();
    }
    var message = document.documentElement.lang === "en-us"
        ? "Mention at least two users."
        : "请至少提及两位用户。";
    return Promise.reject(new Error(message));
};
})();

// mentions-popup-render
(function () {
window.dashAntdFunctions = window.dashAntdFunctions || {};
window.dashAntdFunctions.mentions = window.dashAntdFunctions.mentions || {};

window.dashAntdFunctions.mentions.popupRender = function (menu) {
    return React.createElement(
        "div",
        null,
        menu,
        React.createElement(
            "div",
            {
                style: {
                    borderTop: "1px solid var(--ant-color-border-secondary)",
                    color: "var(--ant-color-text-secondary)",
                    padding: "8px 12px"
                }
            },
            "使用 @ 提及协作者"
        )
    );
};
})();

// menu-custom-popup
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.menu = dacfuncs.menu || {};

dacfuncs.menu.navigationPopup = function (node, {item}) {
    var children = React.Children.map(item.children, function (child) {
        if (!React.isValidElement(child)) return null;
        return React.createElement("div", { key: child.key, style: { minWidth: 0 } }, child);
    });
    return React.createElement(
        "div",
        {
            "data-menu-navigation-popup": true,
            "className": (
                "bg-white text-black/[0.88] " +
                "dark:bg-[#1f1f1f] dark:text-white/[0.88]"
            ),
            style: {
                display: "flex",
                flexDirection: "column",
                gap: 16,
                width: 480,
                maxWidth: "calc(100vw - 24px)",
                padding: 16,
                borderRadius: 8,
                boxShadow: "0 6px 16px 0 rgba(0, 0, 0, 0.08)"
            }
        },
        React.createElement(
            "h3",
            {
                "className": (
                    "border-b border-solid border-black/[0.06] text-inherit " +
                    "dark:border-white/[0.12]"
                ),
                style: {
                    margin: 0,
                    paddingBottom: 8,
                    fontSize: 24,
                    fontWeight: 600,
                    lineHeight: 1.333
                }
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
                    columnGap: 16
                }
            },
            children
        )
    );
};
})();

// modal-draggable
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackModal = dacfuncs.feedbackModal || {};

dacfuncs.feedbackModal.draggable = function (panel) {
    let drag;
    return window.React.createElement("div", {
        onPointerDown(event) {
            if (event.button !== 0 || !event.target.closest(".dac-feedback-modal-drag-handle")) return;
            const node = event.currentTarget;
            const rect = node.getBoundingClientRect();
            drag = {
                id: event.pointerId, x: event.clientX, y: event.clientY, rect,
                left: Number(node.dataset.x || 0), top: Number(node.dataset.y || 0),
            };
            node.setPointerCapture(event.pointerId);
        },
        onPointerMove(event) {
            if (drag?.id !== event.pointerId) return;
            const node = event.currentTarget;
            const clamp = (value, min, max) => Math.max(min, Math.min(value, max));
            const x = drag.left + clamp(event.clientX - drag.x,
                -drag.rect.left, document.documentElement.clientWidth - drag.rect.right);
            const y = drag.top + clamp(event.clientY - drag.y,
                -drag.rect.top, document.documentElement.clientHeight - drag.rect.bottom);
            node.dataset.x = x;
            node.dataset.y = y;
            node.style.translate = `${x}px ${y}px`;
        },
        onLostPointerCapture() { drag = undefined; },
    }, panel);
};
})();

// modal-footer-render
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackModal = dacfuncs.feedbackModal || {};

dacfuncs.feedbackModal.footer = function (_, buttons, options) {
    const h = window.React.createElement;
    return h(window.React.Fragment, null,
        h("details", { style: { display: "inline-block", marginInlineEnd: 12 } },
            h("summary", null, options.label), h("code", null, "footer(...)")),
        h(buttons.CancelBtn), h(buttons.OkBtn)
    );
};
})();

// pagination-custom-size-changer
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.pagination = dacfuncs.pagination || {};

dacfuncs.pagination.sizeChanger = function (props, options) {
    return React.createElement(
        "input",
        {
            type: "number",
            defaultValue: props.value,
            disabled: props.disabled,
            className: props.className,
            "aria-label": options.label,
            min: 1,
            step: 1,
            style: {
                width: 100, padding: "4px 8px",
                border: "1px solid var(--ant-color-border, #d9d9d9)",
                borderRadius: "var(--ant-border-radius, 6px)",
                background: "var(--ant-color-bg-container, white)",
                color: "var(--ant-color-text, inherit)",
            },
            onBlur: function ({currentTarget}) {
                const value = currentTarget.valueAsNumber;
                const valid = Number.isSafeInteger(value) && value > 0;
                currentTarget.value = valid ? value : props.value;
                if (valid && value !== props.value) props.onChange(value);
            },
            onKeyDown: function (event) {
                if (event.key === "Enter") event.currentTarget.blur();
            },
        }
    );
};
})();

// popconfirm-shift
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackPopconfirm = dacfuncs.feedbackPopconfirm || {};

dacfuncs.feedbackPopconfirm.scrollViewport = function (trigger) {
    return trigger?.closest("#popconfirm-shift-viewport") || document.body;
};
})();

// popover-shift
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayPopover = dacfuncs.dataDisplayPopover || {};

dacfuncs.dataDisplayPopover.scrollViewport = function (trigger) {
    return trigger?.closest("#popover-shift-viewport") || document.getElementById("popover-shift-viewport") || document.body;
};
})();

// progress-format
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.daysFormat = function (percent) {
    return percent + " Days";
};

dacfuncs.progress.doneFormat = function () {
    return "Done";
};
})();

// progress-line-steps
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.floorRounding = function (step) {
    return Math.floor(step);
};
})();

// progress-responsive-circle
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackProgress = dacfuncs.feedbackProgress || {};

dacfuncs.feedbackProgress.inlineLabel = function (percent, _success, options) {
    return options.label + percent + "%";
};
})();

// rate-character-function
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.rate = dacfuncs.rate || {};

dacfuncs.rate.numberCharacter = function (props) {
    return String((props && props.index || 0) + 1);
};

dacfuncs.rate.moodCharacter = function (props) {
    var moods = ["☹", "☹", "😐", "☺", "☺"];
    return moods[props && props.index || 0];
};
})();

// result-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackResult = dacfuncs.feedbackResult || {};

dacfuncs.feedbackResult.classNames = function (info) {
    return {root: info.props.status === "error" ? "dac-feedback-result-error" : "dac-feedback-result-success"};
};

dacfuncs.feedbackResult.styles = function (info) {
    const type = info.props.status === "error" ? "error" : "success";
    return {
        root: {backgroundColor: `var(--ant-color-${type}-bg)`, border: `1px dashed var(--ant-color-${type}-border)`},
        title: {color: `var(--ant-color-${type}-text)`},
    };
};
})();

// select-custom-label
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.labelRender = function (props) {
    return props.label ? props.value : React.createElement("span", null, "无匹配选项");
};
})();

// select-custom-popup
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntrySelect = dacfuncs.dataEntrySelect || {};

function AddOption({menu, labels, select}) {
    const [text, setText] = React.useState("");
    const input = React.useRef(null);
    const {Button, Divider, Flex} = window.dash_antd_components;
    const value = text.trim();
    const exists = select.options.some(option => option.value === value);
    function add() {
        if (!value || exists) return;
        select.setProps({options: [...select.options, {label: value, value}]});
        setText("");
        input.current?.focus();
    }
    return React.createElement("div", null, menu,
        React.createElement(Divider, {style: {margin: "8px 0"}}),
        React.createElement(Flex, {gap: "small", style: {padding: "0 8px 4px"},
            onMouseDown: event => event.stopPropagation()},
            React.createElement("input", {ref: input, value: text, className: "ant-input",
                "aria-label": labels.placeholder, placeholder: labels.placeholder,
                onChange: event => setText(event.target.value),
                onKeyDown: event => {
                    if (event.key !== "Escape") event.stopPropagation();
                    if (event.key === "Enter") { event.preventDefault(); add(); }
                }}),
            React.createElement(Button, {type: "text", disabled: !value || exists,
                onMouseDown: event => event.preventDefault(), onClick: add}, labels.label)));
}

dacfuncs.dataEntrySelect.addOption = function (menu, labels, context) {
    return React.createElement(AddOption, {menu, labels, select: context.props});
};
})();

// select-custom-tag
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.tagRender = function (props) {
    var dac = window.dash_antd_components;
    return React.createElement(
        dac.Tag,
        { color: props.value, closable: Boolean(props.closable) },
        props.label
    );
};
})();

// select-custom-tokenization
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.tokenize = function (input) {
    var tokens = [];
    var regex = /"([^"]*)"|([^,\n]+)/g;
    var match = regex.exec(input);
    while (match) {
        tokens.push((match[1] || match[2]).trim());
        match = regex.exec(input);
    }
    return tokens.filter(Boolean);
};
})();

// select-users
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntrySelect = dacfuncs.dataEntrySelect || {};

dacfuncs.dataEntrySelect.userOption = function (option) {
    const {Avatar, Flex} = window.dash_antd_components;
    return React.createElement(Flex, {align: "center", gap: "small"},
        React.createElement(Avatar, {size: "small"}, option.label.charAt(0)), option.label);
};
})();

// sheet-kpi-trend
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};

dacfuncs.s2.fallbackLabel = function (value) {
    return value == null ? "-" : value;
};

dacfuncs.s2.kpiDataCell = function (viewMeta, spreadsheet, _options, context) {
    var PROGRESS_BAR = { width: 80, height: 10, innerHeight: 6 };
    var EXPECTED_LINE = { width: 1, height: 12, color: "#000" };
    var STATUS_COLOR = { healthy: "#30BF78", late: "#FAAD14", danger: "#F4664A" };
    var DERIVE_COLOR = { up: "#F4664A", down: "#30BF78" };
    var CONTAINER_COLOR = "#E9E9E9";
    var PADDING = 10;

    function getStatusColorByProgress(realProgress, expectedProgress) {
        var leftWorker = expectedProgress - realProgress;
        if (leftWorker <= 0.1) return STATUS_COLOR.healthy;
        if (leftWorker <= 0.3) return STATUS_COLOR.late;
        return STATUS_COLOR.danger;
    }

    class KpiStrategyDataCell extends context.DataCell {
        initCell() {
            super.initCell();
            this.renderProgressBar();
            this.renderDeriveValue();
        }

        getFormattedFieldValue() {
            var data = this.meta.data && this.meta.data.raw;
            if (!data || !data.isProgress) return super.getFormattedFieldValue();
            return { formattedValue: `${data.value * 100} %`, value: data.value };
        }

        renderDeriveValue() {
            var data = this.meta.data && this.meta.data.raw;
            if (!data || data.isExtra) return;
            var value = data.compare || "";
            var isDown = value.startsWith("-");
            var text = (isDown ? "↓" : "↑") + value.replace("-", "");
            var textStyle = { fill: isDown ? DERIVE_COLOR.down : DERIVE_COLOR.up, fontSize: 12 };
            var bottom = this.textShape.getBBox().bottom;
            var textWidth = this.spreadsheet.measureTextWidth(text, textStyle);
            this.renderTextShape(
                {
                    ...textStyle,
                    x: this.meta.x + this.meta.width - textWidth - PADDING,
                    y: bottom,
                    text: text,
                },
                { shallowRender: true }
            );
        }

        renderProgressBar() {
            var meta = this.meta;
            var originData = meta.data && meta.data.raw;
            if (!meta.data || !originData || !originData.isProgress) return;
            var currentProgress = originData.value;
            var expectedProgress = originData.expectedValue;
            var currentProgressWidth = Math.min(PROGRESS_BAR.width * currentProgress, PROGRESS_BAR.width);
            var startX = meta.x + meta.width - PROGRESS_BAR.width - PADDING;

            this.appendChild(new context.Rect({ style: {
                x: startX,
                y: meta.y + (meta.height - PROGRESS_BAR.height) / 2,
                width: PROGRESS_BAR.width,
                height: PROGRESS_BAR.height,
                fill: CONTAINER_COLOR,
            }}));
            this.appendChild(new context.Rect({ style: {
                x: startX,
                y: meta.y + (meta.height - PROGRESS_BAR.innerHeight) / 2,
                width: currentProgressWidth,
                height: PROGRESS_BAR.innerHeight,
                fill: getStatusColorByProgress(currentProgress, expectedProgress),
            }}));

            var expectedX = startX + PROGRESS_BAR.width * expectedProgress;
            this.appendChild(new context.Line({ style: {
                x1: expectedX,
                y1: meta.y + (meta.height - EXPECTED_LINE.height) / 2,
                x2: expectedX,
                y2: meta.y + (meta.height - EXPECTED_LINE.height) / 2 + EXPECTED_LINE.height,
                stroke: EXPECTED_LINE.color,
                lineWidth: EXPECTED_LINE.width,
                opacity: 0.25,
            }}));
        }
    }

    return new KpiStrategyDataCell(viewMeta, spreadsheet);
};
})();

// sheet-mini-chart
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};

dacfuncs.s2.miniChartTextColor = function (value, cellInfo, _cell, _options, context) {
    var meta = cellInfo && cellInfo.meta;
    var colIndex = cellInfo && cellInfo.colIndex;
    var token = context.token;
    if (colIndex === 0 || !value || !meta || !meta.fieldValue) {
        return {};
    }
    return { fill: value > 0 ? token.colorError : token.colorSuccess };
};
})();

// sheet-population-analysis
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};
var s2PopulationHelpers = {};
s2PopulationHelpers.clamp = function (value, min, max) { return Math.min(max, Math.max(min, value)); };
s2PopulationHelpers.finiteNumber = function (value) {
    var number = Number(value);
    return Number.isFinite(number) ? number : null;
};
s2PopulationHelpers.scaleIndex = function (value, min, max, steps) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null) return 0;
    return Math.min(steps - 1, Math.floor(s2PopulationHelpers.clamp((number - min) / (max - min), 0, 1) * steps));
};
s2PopulationHelpers.formatPercent = function (value, signed) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null) return String(value);
    return `${signed && number > 0 ? '+' : ''}${number}${number === 0 ? '' : '%'}`;
};
s2PopulationHelpers.appendText = function (parent, text, style) {
    var node = document.createElement('div');
    node.textContent = String(text);
    Object.assign(node.style, style || {});
    parent.appendChild(node);
    return node;
};
s2PopulationHelpers.appendDivider = function (root, token) {
    var divider = document.createElement('div');
    divider.style.borderTop = `1px solid ${token.colorSplit}`;
    divider.style.margin = '8px -12px';
    root.appendChild(divider);
};
s2PopulationHelpers.hierarchyValues = function (items) {
    return (Array.isArray(items) ? items : []).map(function (item) {
        return item && item.value !== undefined ? item.value : null;
    }).filter(function (value) { return value !== null && value !== undefined && value !== ''; });
};
s2PopulationHelpers.queryValues = function (query, fieldOrder) {
    query = query || {};
    var keys = Array.isArray(fieldOrder) && fieldOrder.length ? fieldOrder : Object.keys(query);
    return keys.filter(function (key) {
        return !key.startsWith('$$') && query[key] !== null && query[key] !== undefined && query[key] !== '';
    }).map(function (key) { return query[key]; });
};
s2PopulationHelpers.functionCall = function (argsLike) {
    var args = Array.from(argsLike);
    return { args: args.slice(0, -2), context: args[args.length - 1] };
};
s2PopulationHelpers.deltaStyle = function (value, token) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null || number === 0) return { background: token.colorFillSecondary, text: token.colorText };
    var negative = number < 0;
    var limit = negative ? 50 : 100;
    var index = s2PopulationHelpers.scaleIndex(Math.abs(number), 0, limit, 6);
    var colors = negative
        ? [token.colorSuccessBg, token.colorSuccessBgHover, token.colorSuccessBorder, token.colorSuccessBorderHover, token.colorSuccessHover, token.colorSuccess]
        : [token.colorErrorBg, token.colorErrorBgHover, token.colorErrorBorder, token.colorErrorBorderHover, token.colorErrorHover, token.colorError];
    return { background: colors[index], text: index >= 4 ? token.colorTextLightSolid : token.colorText };
};

dacfuncs.s2.percentFormatter = function (value) { return s2PopulationHelpers.formatPercent(value, false); };

dacfuncs.s2.signedPercentFormatter = function (value) { return s2PopulationHelpers.formatPercent(value, true); };

dacfuncs.s2.growthText = function (value, _cellInfo, _cell, _options, context) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null || number === 0) return {};
    return { fill: number > 0 ? context.token.colorError : context.token.colorSuccess };
};

dacfuncs.s2.proportionBackground = function (value) {
    var colors = ['#b8e1ff', '#b4d3fb', '#7daaff', '#5b8ff9', '#3d76dd', '#085ec0', '#0756ae', '#0047a5', '#00318a', '#001d70'];
    return { fill: colors[s2PopulationHelpers.scaleIndex(value, 0, 100, colors.length)] };
};

dacfuncs.s2.proportionText = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.scaleIndex(value, 0, 100, 10) >= 5 ? context.token.colorTextLightSolid : context.token.colorText };
};

dacfuncs.s2.deltaBackground = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.deltaStyle(value, context.token).background };
};

dacfuncs.s2.deltaText = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.deltaStyle(value, context.token).text };
};

dacfuncs.s2.populationTooltip = function (cell, defaultOptions, options, context) {
    var token = context.token;
    var meta = cell && cell.getMeta ? cell.getMeta() : {};
    var fieldValue = meta.fieldValue !== undefined ? meta.fieldValue : meta.value;
    var root = document.createElement('div');
    root.style.minWidth = '280px'; root.style.maxWidth = '520px'; root.style.padding = '12px';
    root.style.boxSizing = 'border-box'; root.style.overflow = 'hidden'; root.style.borderRadius = `${token.borderRadiusSM}px`;
    root.style.color = token.colorText; root.style.background = token.colorBgElevated; root.style.fontFamily = token.fontFamily;
    root.style.fontSize = `${token.fontSizeSM}px`;
    if (options.actions && fieldValue && Array.isArray(fieldValue.values)) {
        var actions = document.createElement('div'); actions.style.display = 'grid'; actions.style.gridTemplateColumns = '1fr 1fr';
        actions.style.margin = '-8px -12px 8px'; actions.style.borderBottom = `1px solid ${token.colorSplit}`;
        var addAction = function (label, handler) {
            var button = document.createElement('button'); button.type = 'button'; button.textContent = label;
            Object.assign(button.style, { padding: '10px 12px', border: '0', background: 'transparent', color: token.colorTextSecondary, cursor: 'pointer' });
            button.addEventListener('click', function (event) { event.stopPropagation(); handler(); }); actions.appendChild(button);
        };
        addAction(options.drillLabel, function () { context.emit('tooltip:action', { action: 'drillDown', cell: context.normalizeCell(cell) }); });
        addAction(options.mergeLabel, function () {
            var spreadsheet = cell.spreadsheet;
            var before = spreadsheet && Array.isArray(spreadsheet.options.mergedCellsInfo)
                ? spreadsheet.options.mergedCellsInfo.length
                : 0;
            if (spreadsheet && spreadsheet.interaction) spreadsheet.interaction.mergeCells();
            var after = spreadsheet && Array.isArray(spreadsheet.options.mergedCellsInfo)
                ? spreadsheet.options.mergedCellsInfo.length
                : 0;
            context.emit('tooltip:action', {
                action: after > before ? 'merge' : 'mergeRejected',
                mergedCount: after,
                cell: context.normalizeCell(cell)
            });
        });
        root.appendChild(actions);
        s2PopulationHelpers.appendText(root, fieldValue.label, { fontWeight: String(token.fontWeightStrong), marginBottom: '8px' });
        fieldValue.values.forEach(function (item) {
            var row = document.createElement('div'); row.style.display = 'grid'; row.style.gridTemplateColumns = 'minmax(120px, 1fr) auto'; row.style.gap = '16px'; row.style.padding = '3px 0';
            s2PopulationHelpers.appendText(row, item[0], { color: token.colorTextSecondary });
            s2PopulationHelpers.appendText(row, `${item[1]} | ${options.ratioLabel}: ${item[2]} | ${options.deltaLabel}: ${item[3]}`, { textAlign: 'right' }); root.appendChild(row);
        });
        s2PopulationHelpers.appendDivider(root, token); s2PopulationHelpers.appendText(root, options.mergeHint, { color: token.colorTextTertiary, fontSize: `${token.fontSizeSM}px` }); return root;
    }
    var tooltipData = defaultOptions && defaultOptions.data ? defaultOptions.data : {};
    var headInfo = tooltipData.headInfo || {};
    var spreadsheet = cell && cell.spreadsheet;
    var fields = spreadsheet && spreadsheet.dataCfg && spreadsheet.dataCfg.fields ? spreadsheet.dataCfg.fields : {};
    var columnPath = s2PopulationHelpers.hierarchyValues(headInfo.cols);
    var rowPath = s2PopulationHelpers.hierarchyValues(headInfo.rows);
    if (!columnPath.length) columnPath = s2PopulationHelpers.queryValues(meta.colQuery, fields.columns);
    if (!rowPath.length) rowPath = s2PopulationHelpers.queryValues(meta.rowQuery, fields.rows);
    var tooltipTitle = [columnPath.join(options.pathSeparator), rowPath.join(options.pathSeparator)]
        .filter(Boolean).join(options.groupSeparator) || options.detailTitle;
    s2PopulationHelpers.appendText(root, tooltipTitle, { color: token.colorTextSecondary, lineHeight: `${token.lineHeightSM}`, whiteSpace: 'nowrap' });
    s2PopulationHelpers.appendDivider(root, token);
    var details = Array.isArray(tooltipData.details) ? tooltipData.details : [];
    var addDetail = function (name, value) {
        var row = document.createElement('div');
        Object.assign(row.style, { display: 'grid', gridTemplateColumns: 'minmax(80px, 1fr) auto', gap: '24px', alignItems: 'center', lineHeight: `${token.lineHeight}` });
        s2PopulationHelpers.appendText(row, name, { color: token.colorTextSecondary });
        s2PopulationHelpers.appendText(row, value, { color: token.colorText, textAlign: 'right' });
        root.appendChild(row);
    };
    if (details.length) {
        details.forEach(function (detail) {
            addDetail(detail.name, detail.value);
        });
    } else {
        var valueField = meta.valueField || meta.field;
        var fieldMeta = spreadsheet && spreadsheet.dataCfg && Array.isArray(spreadsheet.dataCfg.meta)
            ? spreadsheet.dataCfg.meta.find(function (item) { return item.field === valueField; })
            : null;
        addDetail(fieldMeta && fieldMeta.name ? fieldMeta.name : valueField || options.detailTitle, cell && cell.getActualText ? cell.getActualText() : fieldValue);
    }
    return root;
};

dacfuncs.s2.populationGridColumnWidth = function (node) {
    var spreadsheet = node.spreadsheet;
    var dataTheme = spreadsheet.theme.dataCell;
    var colTheme = spreadsheet.theme.colCell;
    var ratios = spreadsheet.options.style.dataCell.valuesCfg.widthPercent.map(function (value) {
        return value > 1 ? value / 100 : value;
    });
    var valueField = spreadsheet.dataCfg.fields.values[0];
    var contentWidth = 0;
    spreadsheet.dataCfg.data.forEach(function (record) {
        if (!spreadsheet.dataCfg.fields.columns.every(function (field) {
            return !node.query || !(field in node.query) || record[field] === node.query[field];
        })) return;
        var value = record[valueField];
        contentWidth = Math.max(contentWidth, spreadsheet.measureTextWidth(value.label, dataTheme.bolderText));
        value.values.forEach(function (row) {
            row.forEach(function (text, index) {
                var textWidth = Math.max(
                    spreadsheet.measureTextWidth(String(text), dataTheme.text),
                    spreadsheet.measureTextWidth(String(text), dataTheme.bolderText),
                    spreadsheet.measureTextWidth(String(text), dataTheme.minorText)
                );
                // S2 reserves icon space even when this metric has no icon condition.
                contentWidth = Math.max(contentWidth, (textWidth + dataTheme.icon.size + dataTheme.icon.margin.left + 1) / ratios[index]);
            });
        });
    });
    var dataPadding = dataTheme.cell.padding;
    var colPadding = colTheme.cell.padding;
    return Math.ceil(Math.max(
        contentWidth + dataPadding.left + dataPadding.right + dataTheme.cell.verticalBorderWidth * 2,
        spreadsheet.measureTextWidth(node.value, colTheme.bolderText) + colPadding.left + colPadding.right
    ) + 1);
};

dacfuncs.s2.comparisonDataCell = function () {
    var call = s2PopulationHelpers.functionCall(arguments); var context = call.context; var viewMeta = call.args[0]; var spreadsheet = call.args[1];
    class ComparisonDataCell extends context.DataCell {
        initCell() {
            super.initCell(); var valueLength = this.spreadsheet.dataCfg.fields.values.length; if (this.meta.colIndex % valueLength !== 0) return;
            var style = this.getStyle().cell;
            this.appendChild(new context.Line({ style: { x1: this.meta.x, y1: this.meta.y, x2: this.meta.x, y2: this.meta.y + this.meta.height, stroke: context.token.colorPrimary, lineWidth: Math.max(2, style.verticalBorderWidth || 1), opacity: 0.65 }}));
        }
    }
    return new ComparisonDataCell(viewMeta, spreadsheet);
};

dacfuncs.s2.populationGroupColCell = function () {
    var call = s2PopulationHelpers.functionCall(arguments); var context = call.context; var node = call.args[0]; var spreadsheet = call.args[1]; var rest = call.args.slice(2);
    class PopulationGroupColCell extends context.ColCell {
        initCell() {
            super.initCell(); var fill = this.meta.value === 'people-group-a' ? '#6385f1' : this.meta.value === 'people-group-b' ? '#74d59d' : null;
            if (!fill || !this.textShape) return; var box = this.textShape.getBBox();
            this.appendChild(new context.Rect({ style: { x: box.x - 7, y: box.y, width: 4, height: box.height, fill: fill }}));
        }
    }
    return new PopulationGroupColCell(node, spreadsheet, ...rest);
};
})();

// slider-tooltip-formatter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.slider = dacfuncs.slider || {};

dacfuncs.slider.percentFormatter = function (value) {
    return value == null ? "" : value + "%";
};
})();

// statistic-formatter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.statistic = dacfuncs.statistic || {};

dacfuncs.statistic.countUpFormatter = function (value) {
    return React.createElement(window.dash_antd_components.CountUp, {
        end: Number(value),
        separator: ","
    });
};
})();

// statistic-timer
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayTimer = dacfuncs.dataDisplayTimer || {};

dacfuncs.dataDisplayTimer.halfway = function (remaining) {
    if (!Number.isFinite(remaining) || remaining > 5000) return;
    const output = document.getElementById("statistic-timer-change");
    if (!output || output.dataset.observed) return;
    output.dataset.observed = "true";
    output.textContent = "onChange: " + Math.round(remaining) + " ms";
};
})();

// steps-custom-progress-dot
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.steps = dacfuncs.steps || {};

dacfuncs.steps.progressPopover = function (dot, info, options, context) {
    var dac = window.dash_antd_components;
    var item = info && info.item ? info.item : {};
    var props = context && context.props ? context.props : {};
    var index = info && typeof info.index === "number" ? info.index : 0;
    var current = typeof props.current === "number" ? props.current : 0;
    var initial = typeof props.initial === "number" ? props.initial : 0;
    var stepIndex = initial + index;
    var status = item.status || (info && info.status);
    if (!status) {
        status = stepIndex < current
            ? "finish"
            : stepIndex === current
                ? (props.status || "process")
                : "wait";
    }
    return React.createElement(
        dac.Popover,
        { content: (options.step || "Step") + " " + index + " · " + (options.status || "Status") + ": " + status },
        dot
    );
};
})();

// table-controlled-filter-sorter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.compareAge = function (left, right) {
    return Number(left.age || 0) - Number(right.age || 0);
};

dacfuncs.table.compareTextLength = function (left, right, sortOrder, options) {
    return String(left[options.field] || "").length - String(right[options.field] || "").length;
};

dacfuncs.table.filterName = function (value, record) {
    return String(record.name || "").includes(String(value));
};

dacfuncs.table.filterAddress = function (value, record) {
    return String(record.address || "").startsWith(String(value));
};
})();

// table-custom-empty
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.filterAgeRange = function (value, record) {
    return value === "gte35" ? record.age >= 35 : record.age < 18;
};

dacfuncs.table.filterEmpty = function (componentName) {
    if (componentName === "Table.filter") {
        return React.createElement(window.dash_antd_components.Empty, {
            image: "simple", description: "暂无筛选项"
        });
    }
};
})();

// table-dynamic-settings
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.expandedRow = function (record) {
    return React.createElement("p", { style: { margin: 0 } }, record.description);
};

dacfuncs.table.rowExpandable = function (record) {
    return Boolean(record.canExpand);
};

dacfuncs.table.cellChanged = function (record, previous, options) {
    return record[options.field] !== previous[options.field];
};

dacfuncs.table.dynamicActions = function () {
    return React.createElement(
        window.dash_antd_components.Space, { size: "medium" },
        React.createElement("a", null, "删除"),
        React.createElement("a", null, "更多操作",
            React.createElement(window.dash_antd_components.Icon, { icon: "down-outlined" }))
    );
};
})();

// table-merged-cells
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.cellProps = function (record, index, options) {
    return (record.cellProps && record.cellProps[options.field]) || {};
};
})();

// table-nested
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.expandedContent = function (record) {
    return record.expandedContent;
};
})();

// table-row-selection
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.checkboxProps = function (record) {
    return { disabled: Boolean(record.disabled), name: String(record.name || "") };
};
})();

// table-virtual
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.virtualActions = function () {
    return React.createElement(
        window.dash_antd_components.Space, null,
        React.createElement("a", null, "操作 1"),
        React.createElement("a", null, "操作 2")
    );
};
})();

// tabs-icon
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

dacfuncs.tabs.bareSvgIcon = function (props, DefaultTabBar, options) {
    const heart = React.createElement("svg", {
        viewBox: "0 0 24 24", width: "1em", height: "1em", fill: "currentColor", "aria-hidden": true,
    }, React.createElement("path", {
        d: "M12 20.7l-1.4-1.3C5.4 14.8 2 11.7 2 8a5 5 0 0 1 10-1.7A5 5 0 0 1 22 8c0 3.7-3.4 6.8-8.6 11.4L12 20.7z",
    }));
    return React.createElement(DefaultTabBar, props, node => {
        if (node.props["data-node-key"] !== options.key) return node;
        return React.cloneElement(node, {}, React.Children.map(node.props.children, child => {
            if (child?.props?.role !== "tab") return child;
            return React.cloneElement(child, {}, React.Children.map(child.props.children, content => {
                if (!content?.props?.className?.endsWith("-tab-icon")) return content;
                return React.cloneElement(content, {}, heart);
            }));
        }));
    });
};
})();

// tabs-overflow-popup
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

function NavigationTabsSearchPopup({menu, restTabs, onClose, options, activeKey, token}) {
    const [query, setQuery] = React.useState("");
    const menuRef = React.useRef(null);
    const keys = new Set(restTabs
        .filter(tab => String(tab.label).toLowerCase().includes(query.trim().toLowerCase()))
        .map(tab => tab.key));
    const children = [];
    React.Children.forEach(menu.props.children, child => {
        if (keys.has(child.key)) children.push(child);
    });
    return React.createElement(
        "div",
        {
            style: {
                width: 208, background: token.colorBgElevated,
                boxShadow: token.boxShadowSecondary, borderRadius: token.borderRadiusLG,
                overflow: "hidden",
            },
            onKeyDown: event => {
                if (event.key === "Escape") {
                    setQuery("");
                    onClose();
                    document.getElementById(menu.props.id.replace(/-popup$/, ""))?.focus();
                }
            },
        },
        React.createElement("div", {
            style: {padding: 8, borderBottom: "1px solid " + token.colorBorderSecondary},
        }, React.createElement("input", {
            type: "search",
            "aria-label": options.placeholder,
            placeholder: options.placeholder,
            value: query,
            onChange: event => setQuery(event.target.value),
            onKeyDown: event => {
                if (event.key === "ArrowDown" || event.key === "ArrowUp") {
                    event.preventDefault();
                    menuRef.current?.focus();
                }
            },
            style: {
                width: "100%", padding: "4px 8px", background: token.colorBgContainer,
                color: token.colorText, border: "1px solid " + token.colorBorder,
                borderRadius: token.borderRadius,
            },
        })),
        children.length ? React.createElement(
            "div", {style: {maxHeight: 300, overflowY: "auto"}},
            React.cloneElement(menu, {
                ref: menuRef,
                selectedKeys: [activeKey],
                onClick: info => {
                    setQuery("");
                    menu.props.onClick(info);
                },
            }, children)
        ) : React.createElement("div", {
            role: "status",
            style: {padding: 12, textAlign: "center", color: token.colorTextSecondary},
        }, options.empty)
    );
}

dacfuncs.tabs.popupRender = function (menu, {restTabs, onClose}, options, context) {
    return React.createElement(NavigationTabsSearchPopup, {
        menu, restTabs, onClose, options, activeKey: context.props.activeKey, token: context.token,
    });
};
})();

// tooltip-shift
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataDisplayTooltip = dacfuncs.dataDisplayTooltip || {};

dacfuncs.dataDisplayTooltip.scrollViewport = function (trigger) {
    return trigger?.closest("#tooltip-shift-viewport") || document.getElementById("tooltip-shift-viewport") || document.body;
};
})();

// tour-actions
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.actions = function (originNode, info, options) {
    return React.createElement(
        React.Fragment,
        null,
        info.current < info.total - 1 && React.createElement(window.dash_antd_components.Button, {
            size: "small",
            onClick: () => window.dash_clientside.set_props(options.id, {open: false}),
            children: options.label
        }),
        originNode
    );
};
})();

// tour-indicators
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.indicators = function (current, total) {
    return React.createElement(
        "span",
        { style: { color: "var(--ant-color-text-secondary)" } },
        (current + 1) + " / " + total
    );
};
})();

// transfer-advanced
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.renderFooter = function (_, info) {
    var direction = info && info.direction === "left" ? "源列表" : "目标列表";
    return React.createElement(
        "div",
        { style: { padding: "8px 12px", color: "var(--ant-color-text-secondary)" } },
        direction + "底部"
    );
};
})();

// transfer-search
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.filterDescription = function (inputValue, option) {
    return String(option && option.description || "")
        .toLowerCase()
        .includes(String(inputValue || "").toLowerCase());
};
})();

// transfer-select-all-labels
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.targetSelectAllLabel = function (info) {
    return String(info.selectedCount) + "/" + String(info.totalCount);
};
})();

// transfer-table
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryTransfer = dacfuncs.dataEntryTransfer || {};

dacfuncs.dataEntryTransfer.filter = function (query, item) {
    return [item.title, item.description].some(text => text.toLowerCase().includes(query.toLowerCase()));
};

dacfuncs.dataEntryTransfer.table = function (list, labels) {
    const columns = [{dataIndex: "title", title: labels.title}];
    if (list.direction === "left") columns.push({dataIndex: "description", title: labels.description});
    const visible = new Set(list.filteredItems.map(item => item.key));
    return React.createElement(window.dash_antd_components.Table, {
        rowKey: "key", size: "small", pagination: false,
        columns, dataSource: list.filteredItems, selectedRowKeys: list.selectedKeys,
        scroll: {x: "max-content", y: 230},
        rowSelection: {getCheckboxProps: item => ({disabled: list.disabled || item.disabled})},
        setProps: ({selectedRowKeys}) => {
            if (!selectedRowKeys) return;
            const hidden = list.selectedKeys.filter(key => !visible.has(key));
            list.onItemSelectAll([...new Set([...hidden, ...selectedRowKeys])], "replace");
        },
    });
};
})();

// transfer-tree
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryTransfer = dacfuncs.dataEntryTransfer || {};

dacfuncs.dataEntryTransfer.tree = function (list, options, context) {
    if (list.direction !== "left") return undefined;
    const moved = new Set(context.props.targetKeys);
    function mark(nodes) {
        return nodes.map(node => ({...node, disabled: moved.has(node.key) || list.disabled,
            children: node.children ? mark(node.children) : undefined}));
    }
    return React.createElement(window.dash_antd_components.Tree, {
        treeData: mark(options.nodes),
        checkable: true, checkStrictly: true, defaultExpandAll: true, selectable: false,
        checkedKeys: [...moved, ...list.selectedKeys],
        setProps: ({checkedKeys, eventKey, eventType}) => {
            if (eventType === "check" && !moved.has(eventKey)) {
                list.onItemSelect(eventKey, checkedKeys.checked.includes(eventKey));
            }
        },
    });
};
})();

// tree-icon
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.selectedIcon = function (nodeProps) {
    return React.createElement(window.dash_antd_components.Icon, {
        icon: nodeProps.selected ? "frown-filled" : "frown-outlined"
    });
};
})();

// tree-search
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.filterNode = function (node, options) {
    var query = String((options && options.query) || "").toLowerCase();
    return Boolean(query) && String(node.title || "").toLowerCase().includes(query);
};
})();

// tree-select-style-class
(function () {
window.dashAntdFunctions = window.dashAntdFunctions || {};
window.dashAntdFunctions.treeSelect = window.dashAntdFunctions.treeSelect || {};

window.dashAntdFunctions.treeSelect.semanticStyles = function (info) {
    if (info.props.size !== "medium") {
        return {};
    }
    return {
        suffix: { color: "var(--ant-color-purple)" },
        popup: { item: { color: "var(--ant-color-purple)" } }
    };
};
})();

// tree-switcher-icon
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.switcherIcon = function (nodeProps) {
    return React.createElement(window.dash_antd_components.Icon, {
        icon: "down-outlined",
        style: {
            transform: nodeProps.expanded ? "rotate(0deg)" : "rotate(-90deg)",
            transition: "transform 0.3s"
        }
    });
};
})();

// upload-avatar
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.avatarBeforeUpload = function (file) {
    var isJpgOrPng = file && (file.type === "image/jpeg" || file.type === "image/png");
    var isLt2M = file && file.size / 1024 / 1024 < 2;
    return Boolean(isJpgOrPng && isLt2M);
};
})();

// upload-custom-list
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.fileSizeExtra = function (file) {
    var size = file && file.size ? file.size : 0;
    return "(" + (size / 1024 / 1024).toFixed(2) + "MB)";
};
})();

// upload-custom-preview
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryUpload = dacfuncs.dataEntryUpload || {};
const queuedFiles = new WeakMap();

async function postUpload(action, body, signal) {
    const response = await fetch(action, {method: "POST", body, signal});
    if (!response.ok) throw new Error(`Upload HTTP ${response.status}`);
    const result = await response.json();
    if (!result.success) throw new Error("Upload failed");
    return result;
}

dacfuncs.dataEntryUpload.imageThumbnail = function (file) {
    return createImageBitmap(file).then(image => {
        try {
        const scale = Math.min(1, 160 / Math.max(image.width, image.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(image.width * scale));
        canvas.height = Math.max(1, Math.round(image.height * scale));
        canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL("image/png");
        } finally {
            image.close();
        }
    }, () => "");
};
})();

// upload-file-type
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.pngOnly = function (file) {
    return file && file.type === "image/png" ? true : "LIST_IGNORE";
};
})();

// upload-manual
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryUpload = dacfuncs.dataEntryUpload || {};
const queuedFiles = new WeakMap();

async function postUpload(action, body, signal) {
    const response = await fetch(action, {method: "POST", body, signal});
    if (!response.ok) throw new Error(`Upload HTTP ${response.status}`);
    const result = await response.json();
    if (!result.success) throw new Error("Upload failed");
    return result;
}

dacfuncs.dataEntryUpload.queue = function (fileOrList) {
    const host = document.getElementById("upload-manual-host");
    if (!host) return false;
    if (!queuedFiles.has(host)) queuedFiles.set(host, new Map());
    const files = queuedFiles.get(host);
    if (!Array.isArray(fileOrList)) {
        files.set(fileOrList.uid, fileOrList);
        return false;
    }
    const current = new Set(fileOrList.map(item => item.uid));
    for (const uid of files.keys()) if (!current.has(uid)) files.delete(uid);
    return Promise.all(fileOrList.map(async item => {
        if (item.status === "done") return item;
        const file = files.get(item.uid);
        if (!file) return {...item, status: "error"};
        const body = new FormData();
        body.append("file", file);
        try {
            const response = await postUpload("/api/upload", body);
            files.delete(item.uid);
            return {...item, status: "done", response};
        } catch (error) {
            return {...item, status: "error", response: error.message};
        }
    }));
};
})();

// upload-oss
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryUpload = dacfuncs.dataEntryUpload || {};
const queuedFiles = new WeakMap();

async function postUpload(action, body, signal) {
    const response = await fetch(action, {method: "POST", body, signal});
    if (!response.ok) throw new Error(`Upload HTTP ${response.status}`);
    const result = await response.json();
    if (!result.success) throw new Error("Upload failed");
    return result;
}

dacfuncs.dataEntryUpload.mockOss = function (request) {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
        // A real application obtains these fields from its backend; these values are inert.
        const form = new FormData();
        const key = `demo/${request.file.name}`;
        form.append("key", key);
        form.append("policy", "DEMO_POLICY");
        form.append("signature", "DEMO_SIGNATURE");
        form.append(request.filename, request.file);
        try {
            const response = await postUpload(request.action, form, controller.signal);
            request.onSuccess({...response, key, simulated: true});
        } catch (error) {
            if (!controller.signal.aborted) request.onError(error);
        }
    }, 250);
    return {abort() { clearTimeout(timer); controller.abort(); }};
};
})();

// upload-progress
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.progressFormat = function (percent) {
    if (typeof percent !== "number") {
        return "";
    }
    return percent ? Number.parseFloat(percent.toFixed(2)) + "%" : percent;
};
})();

// upload-sortable-list
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.sortableItem = function (originNode, file, fileList) {
    var index = Array.isArray(fileList)
        ? fileList.findIndex(function (item) { return item && item.uid === file.uid; })
        : 0;
    return React.createElement(
        window.dash_antd_components.Sortable,
        {
            sortableId: file.uid,
            index: Math.max(index, 0),
            elementSelector: ".ant-upload-list-item-container",
            group: "upload-file-list",
            data: { uid: file.uid },
            publishState: false,
            dropAnimation: null,
            transition: { duration: 200, idle: false },
            style: { cursor: "move" }
        },
        originNode
    );
};



// upload-drag-sorting.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderUploadFiles = function (event, fileList) {
        return window.dash_clientside.docs.reorderDragItems(
            event, fileList, file => String(file.uid)
        );
    };
})();
})();

// upload-transform
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryUpload = dacfuncs.dataEntryUpload || {};
const queuedFiles = new WeakMap();

async function postUpload(action, body, signal) {
    const response = await fetch(action, {method: "POST", body, signal});
    if (!response.ok) throw new Error(`Upload HTTP ${response.status}`);
    const result = await response.json();
    if (!result.success) throw new Error("Upload failed");
    return result;
}

dacfuncs.dataEntryUpload.watermark = function (file, options) {
    if (!["image/jpeg", "image/png"].includes(file.type)) return "LIST_IGNORE";
    return createImageBitmap(file).then(async image => {
        try {
        const canvas = document.createElement("canvas");
        canvas.width = image.width;
        canvas.height = image.height;
        const context = canvas.getContext("2d");
        context.drawImage(image, 0, 0);
        const height = Math.min(image.height, Math.max(18, Math.floor(image.height / 8)));
        context.fillStyle = "rgba(0,0,0,.55)";
        context.fillRect(0, image.height - height, image.width, height);
        context.fillStyle = "#fff";
        context.font = `${Math.floor(height * 0.65)}px sans-serif`;
        context.textBaseline = "middle";
        context.fillText(options.text, 4, image.height - height / 2, Math.max(1, image.width - 8));
        const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/png"));
        if (!blob) return "LIST_IGNORE";
        return new File([blob], file.name.replace(/\.[^.]+$/, "") + "-watermarked.png", {type: blob.type});
        } finally {
            image.close();
        }
    }, () => "LIST_IGNORE");
};
})();
/* END GENERATED DEMO FUNCTIONS */

(function installDocumentScrollbar() {
    if (typeof document.getElementById !== "function"
        || typeof ResizeObserver === "undefined"
        || typeof MutationObserver === "undefined") return;

    function mount() {
        var content = document.getElementById("content-scroll");
        var header = document.getElementById("header");
        if (!content || !header) return false;
        if (document.getElementById("document-scrollbar")) return true;

        var scrollbar = document.createElement("div");
        scrollbar.id = "document-scrollbar";
        scrollbar.setAttribute("aria-hidden", "true");
        scrollbar.tabIndex = -1;
        var spacer = document.createElement("div");
        scrollbar.appendChild(spacer);
        document.body.appendChild(scrollbar);
        content.dataset.scrollbarProxy = "true";
        var frame = 0;

        function contentRange() {
            return Math.max(0, content.scrollHeight - content.clientHeight);
        }

        function proxyRange() {
            return Math.max(0, scrollbar.scrollHeight - scrollbar.clientHeight);
        }

        function syncScrollbar() {
            var range = contentRange();
            var top = range ? content.scrollTop / range * proxyRange() : 0;
            if (Math.abs(scrollbar.scrollTop - top) > 0.5) scrollbar.scrollTop = top;
        }

        function measure() {
            frame = 0;
            var headerBottom = Math.max(0, header.getBoundingClientRect().bottom);
            scrollbar.style.top = headerBottom + "px";
            scrollbar.hidden = contentRange() <= 0;
            // Scale the proxy viewport to preserve the native thumb's size ratio.
            var height = content.clientHeight
                ? content.scrollHeight / content.clientHeight * scrollbar.clientHeight
                : 0;
            spacer.style.height = height + "px";
            syncScrollbar();
        }

        function scheduleMeasure() {
            if (!frame) frame = requestAnimationFrame(measure);
        }

        content.addEventListener("scroll", syncScrollbar, { passive: true });
        scrollbar.addEventListener("scroll", function () {
            var range = proxyRange();
            var top = range ? scrollbar.scrollTop / range * contentRange() : 0;
            if (Math.abs(content.scrollTop - top) > 1) content.scrollTop = top;
        }, { passive: true });
        var resize = new ResizeObserver(scheduleMeasure);
        resize.observe(content);
        resize.observe(header);
        function observeChildren() {
            resize.disconnect();
            resize.observe(content);
            resize.observe(header);
            Array.from(content.children).forEach(function (child) { resize.observe(child); });
            scheduleMeasure();
        }
        new MutationObserver(observeChildren).observe(content, { childList: true, subtree: true });
        new MutationObserver(scheduleMeasure).observe(document.documentElement, {
            attributes: true, attributeFilter: ["class", "dir"]
        });
        window.addEventListener("resize", scheduleMeasure, { passive: true });
        observeChildren();
        return true;
    }

    if (!mount()) {
        var observer = new MutationObserver(function () {
            if (mount()) observer.disconnect();
        });
        observer.observe(document.documentElement, { childList: true, subtree: true });
    }
})();

// navigation.js
(function () {
    (() => {
        window.dash_clientside = window.dash_clientside || {};
        window.dash_clientside.docs = window.dash_clientside.docs || {};

        const docsChrome = window.dash_clientside.docs;
        const docsNoUpdate = () => window.dash_clientside.no_update;
        const docsComponent = (type, props, namespace = 'dash_antd_components') => ({ namespace, type, props });
        const docsBasePath = (index, path) => `${(index.base || '/').replace(/\/$/, '')}${path}`;
        const docsPath = (index, path) => {
            const site = window.__docsSite;
            const locale = site && site.locale && document.documentElement.lang;
            return docsBasePath(index, locale ? `/${locale}${path}` : path);
        };

        let routeResolved = false;
        docsChrome.parseRoute = function (pathname, hash, index, previousRoute, preferences) {
            if (!index) return [docsNoUpdate(), docsNoUpdate()];
            const originalPath = (pathname || '/').replace(/\/+$/, '') || '/';
            const base = (index.base || '/').replace(/\/$/, '');
            const suffix = originalPath.startsWith(base + '/') || originalPath === base
                ? originalPath.slice(base.length) : originalPath;
            const languageMatch = suffix.match(/^\/(zh-cn|en-us)(?=\/|$)/);
            const locale = languageMatch && languageMatch[1];
            const path = locale ? (base + suffix.slice(languageMatch[0].length) || '/') : originalPath;
            if (locale && window.__docsSite) {
                window.__docsSite.locale = locale;
                const current = preferences || window.__usagePreferences;
                if (current && current.locale !== locale) {
                    window.dash_clientside.set_props('preferences', {data: {...current, locale}});
                }
            }
            const triggered = window.dash_clientside.callback_context.triggered || [];
            const routeResult = (route, nextPath = docsNoUpdate()) => {
                if (locale) route = {...route, locale};
                if (!routeResolved) route = {...route, initial_path: originalPath};
                routeResolved = true;
                return [
                    previousRoute && previousRoute.kind === route.kind && previousRoute.key === route.key &&
                        previousRoute.pathname === route.pathname && previousRoute.locale === route.locale
                        ? docsNoUpdate() : route,
                    nextPath,
                ];
            };
            if (triggered.length === 1 && triggered[0].prop_id === 'location.hash' && path.includes('/components/')) {
                return [docsNoUpdate(), docsNoUpdate()];
            }
            if (path === (docsBasePath(index, '') || '/')) return routeResult({ kind: 'overview', key: null });
            if (index.api_docs_enabled && path === docsBasePath(index, '/docs')) {
                return routeResult({ kind: 'openapi', key: 'openapi' });
            }
            if (path.includes('/examples/')) {
                const key = path.split('/').pop();
                if (path === docsBasePath(index, `/examples/${key}`) && Object.hasOwn(index.demos, key)) {
                    return routeResult({ kind: 'example', key });
                }
            }
            if (path.includes('/components/')) {
                const key = path.split('/').pop();
                if (path === docsBasePath(index, `/components/${key}`) && Object.hasOwn(index.pages, key)) {
                    return routeResult({ kind: 'component', key });
                }
            }
            if (path === docsBasePath(index, '/components') && hash) {
                const legacyKey = hash.replace(/^#+/, '');
                const pageKey = index.demos[legacyKey] || legacyKey;
                if (Object.hasOwn(index.pages, pageKey)) {
                    return routeResult({ kind: 'component', key: pageKey }, docsPath(index, `/components/${pageKey}`));
                }
            }
            return routeResult({ kind: 'not-found', key: null, pathname: originalPath });
        };

        docsChrome.syncSEO = function(route, localeValue, index) {
            if (!index || !index.seo) return docsNoUpdate();
            const locale = route && ['zh-cn', 'en-us'].includes(route.locale)
                ? route.locale : (localeValue === 'en-us' ? 'en-us' : 'zh-cn');
            const key = route && route.kind === 'component' ? route.key : 'overview';
            const metadata = index.seo.pages[locale][key];
            const valid = route && ['overview', 'component'].includes(route.kind) && Boolean(metadata);
            const enabled = (window.__docsSite || index.seo).indexable;
            function tag(selector, name, attributes) {
                let element = document.head.querySelector(selector);
                if (!element) {
                    element = document.createElement(name);
                    document.head.appendChild(element);
                }
                for (const [key, value] of Object.entries(attributes)) element.setAttribute(key, value);
                return element;
            }
            tag('meta[name="robots"]', 'meta', {name: 'robots', content: valid && enabled ? 'index,follow' : 'noindex,follow'});
            if (!valid) {
                document.title = `${route && route.kind === 'not-found' ? '404' : 'API'} | Dash Ant Design`;
                document.head.querySelectorAll('link[rel="canonical"], link[hreflang], #docs-structured-data, meta[property^="og:"]').forEach(node => node.remove());
                return '';
            }
            const origin = index.seo.site_url.replace(/\/$/, '');
            const pagePath = key === 'overview' ? '/' : `/components/${key}`;
            const url = language => origin + docsBasePath(index, `/${language}${pagePath}`);
            const canonical = url(locale);
            document.title = metadata.title;
            tag('meta[name="description"]', 'meta', {name: 'description', content: metadata.description});
            tag('link[rel="canonical"]', 'link', {rel: 'canonical', href: canonical});
            for (const language of ['zh-cn', 'en-us', 'x-default']) {
                tag(`link[hreflang="${language}"]`, 'link', {rel: 'alternate', hreflang: language,
                    href: url(language === 'x-default' ? 'zh-cn' : language)});
            }
            for (const [name, content] of Object.entries({title: metadata.title, description: metadata.description,
                url: canonical, locale: locale === 'en-us' ? 'en_US' : 'zh_CN', type: 'website', site_name: 'Dash Ant Design'})) {
                tag(`meta[property="og:${name}"]`, 'meta', {property: `og:${name}`, content});
            }
            const home = index.seo.pages[locale].overview;
            const breadcrumbs = [{ '@type': 'ListItem', position: 1, name: home.title.split(' | ').pop(),
                item: origin + docsBasePath(index, `/${locale}/`) }];
            if (key !== 'overview') breadcrumbs.push({'@type': 'ListItem', position: 2, name: metadata.heading, item: canonical});
            const data = {'@context': 'https://schema.org', '@graph': [
                {'@type': 'WebSite', '@id': `${origin}/#website`, url: `${origin}/`, name: 'Dash Ant Design'},
                {'@type': 'WebPage', '@id': canonical, url: canonical, name: metadata.title, description: metadata.description,
                    inLanguage: locale, isPartOf: {'@id': `${origin}/#website`}, breadcrumb: {'@id': `${canonical}#breadcrumb`}},
                {'@type': 'BreadcrumbList', '@id': `${canonical}#breadcrumb`, itemListElement: breadcrumbs}
            ]};
            tag('#docs-structured-data', 'script', {id: 'docs-structured-data', type: 'application/ld+json'}).textContent = JSON.stringify(data);
            return canonical;
        };

        docsChrome.searchResults = function (value, localeValue, previousItems, activeKey, index, labelsByLocale, chromeByLocale) {
            const query = (value || '').trim().toLowerCase();
            if (!index) return [docsNoUpdate(), docsNoUpdate(), docsNoUpdate(), true];
            const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const labels = labelsByLocale[locale];
            const chrome = chromeByLocale[locale];
            const groups = [];
            const matchedKeys = new Set();
            for (const category of index.categories) {
                const children = index.search.filter(item => item.category === category.key && item.keywords.includes(query))
                    .map(item => {
                        matchedKeys.add(item.key);
                        return {
                            key: item.key,
                            label: docsComponent('Span', { 'data-search-key': item.key, children: labels[item.key] }, 'dash_html_components'),
                            extra: labels[`group-${category.key}`],
                        };
                    });
                if (children.length) {
                    groups.push({
                        key: `search-group-${category.key}`, type: 'group',
                        label: labels[`group-${category.key}`], children
                    });
                }
            }
            if (!groups.length) {
                return [[{ key: '__empty', label: chrome.search_empty, disabled: true }], '__empty', [], false];
            }
            const selectedKey = matchedKeys.has(activeKey) ? activeKey : groups[0].children[0].key;
            return [groups, selectedKey, [selectedKey], !value];
        };

        docsChrome.openSearchResult = function (_clicks, activeKey, index) {
            if (!index || !Object.hasOwn(index.pages, activeKey)) return [docsNoUpdate(), docsNoUpdate()];
            return [docsPath(index, `/components/${activeKey}`), ''];
        };

        docsChrome.syncBreadcrumb = function (route, localeValue, index, labelsByLocale, previousItems) {
            if (!index) return [docsNoUpdate(), docsNoUpdate()];
            const locale = localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const labels = labelsByLocale[locale];
            const space = (icon, label) => docsComponent('Space', {
                children: [docsComponent('Icon', { children: null, icon }), label], size: 'small',
            });
            const items = [{ key: 'home', title: space('dashboard-outlined', labels.overview), href: docsPath(index, '/') }];
            const key = route && route.key;
            if (route && route.kind === 'openapi') items.push({key: 'openapi', title: labels.openapi});
            const page = index.pages[key];
            if (page) {
                items[0].className = 'max-md:hidden';
                const category = index.categories.find(item => item.key === page.category);
                items.push({
                    key: `category-${page.category}`,
                    title: space(category.icon, labels[`group-${page.category}`])
                });
                const ancestors = [];
                let parent = page.parent;
                while (parent && index.pages[parent]) {
                    ancestors.unshift(parent);
                    parent = index.pages[parent].parent;
                }
                for (const ancestor of ancestors) {
                    items.push({
                        key: `page-${ancestor}`, title: space(index.pages[ancestor].icon, labels[ancestor]),
                        href: docsPath(index, `/components/${ancestor}`)
                    });
                }
                items.push({ key: `page-${key}`, title: space(page.icon, labels[key]) });
            }
            return [JSON.stringify(items) === JSON.stringify(previousItems) ? docsNoUpdate() : items, locale];
        };

        docsChrome.updateAppearanceChrome = function (preferences, localeValue, previousMenu, chromeByLocale, previousIcon) {
            const value = preferences && typeof preferences === 'object' ? preferences : {};
            const locale = value.locale === 'en-us' || value.locale === 'zh-cn' ? value.locale :
                localeValue === 'en-us' ? 'en-us' : 'zh-cn';
            const labels = chromeByLocale[locale];
            const direction = value.direction === 'rtl' ? 'rtl' : 'ltr';
            const tooltip = labels[direction === 'rtl' ? 'direction_rtl_tooltip' : 'direction_ltr_tooltip'];
            const icon = previousIcon ? JSON.parse(JSON.stringify(previousIcon)) : docsComponent('Icon', { icon: 'swap-outlined' });
            icon.props.style = { ...icon.props.style, transform: direction === 'rtl' ? 'scaleX(-1)' : 'scaleX(1)' };
            if (!previousMenu || !Array.isArray(previousMenu.items)) {
                return [tooltip, tooltip, icon, docsNoUpdate()];
            }
            const menu = JSON.parse(JSON.stringify(previousMenu));
            const menuLabels = {
                'theme-system': 'system_theme', 'theme-light': 'light_theme',
                'theme-dark': 'dark_theme', 'theme-compact': 'compact_theme', 'theme-happy': 'happy_theme'
            };
            for (const item of menu.items) {
                const labelKey = menuLabels[item.key];
                if (!labelKey) continue;
                const children = item.label.props.children;
                children[0].props.children = labels[labelKey];
            }
            return [tooltip, tooltip, icon,
                JSON.stringify(menu) === JSON.stringify(previousMenu) ? docsNoUpdate() : menu];
        };

        docsChrome.updateThemeBadges = function (preferences) {
            const value = preferences || {};
            const theme = ['system', 'light', 'dark'].includes(value.theme) ? value.theme : 'system';
            return [theme === 'system', theme === 'light', theme === 'dark', value.compact, value.happy]
                .map(selected => selected ? {} : { display: 'none' });
        };
    })();

})();

// table-virtual.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.updateVirtualTableData = function (count, empty, preferences) {
        const length = empty ? 0 : Math.max(0, Math.min(10000, Number(count) || 0));
        const english = preferences && preferences.locale === 'en-us';
        const rows = Array.from({ length }, (_, index) => ({
            id: index,
            firstName: `小明 ${index.toString(16)}`,
            lastName: '王',
            age: 25 + index % 10,
            group: `${english ? 'Group' : '分组'} ${Math.floor(index / 4)}`,
            address1: `北京市公园路 ${index} 号`,
            address2: `上海市公园路 ${index} 号`,
            address3: `杭州市公园路 ${index} 号`,
            description: `北京市公园路 ${index} 号`,
            canExpand: index % 2 === 0,
            cellProps: {
                group: { rowSpan: index % 4 === 0 ? 4 : 0 },
                age: { colSpan: index % 4 === 0 ? 2 : 1 },
                address1: { colSpan: index % 4 === 0 ? 0 : 1 },
            },
        }));
        return [rows, Boolean(empty) || length < 1000];
    };

})();

// listy-virtual.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.populateVirtualListy = function (id) {
        if (!id) return window.dash_clientside.no_update;
        return Array.from({ length: 10000 }, (_, index) => ({ id: index, children: `Virtual item ${index}` }));
    };

})();

// dnd-sort-order.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    // Optimistic sortables report the final source.index even when the target is the source itself.
    window.dash_clientside.docs.reorderDragItems = function (event, items, getId) {
        const noUpdate = window.dash_clientside.no_update;
        if (!event || event.type !== "dragEnd" || event.canceled || !Array.isArray(items)) return noUpdate;
        const source = event.source;
        const target = event.target;
        if (!source || source.id == null || !target || target.id == null) return noUpdate;
        const ids = items.map(getId);
        if (new Set(ids).size !== ids.length) return noUpdate;
        const from = ids.indexOf(source.id);
        const targetIndex = ids.indexOf(target.id);
        if (from < 0 || targetIndex < 0) return noUpdate;
        const to = Number.isInteger(source.index) ? source.index : targetIndex;
        if (to < 0 || to >= items.length || from === to) return noUpdate;
        const next = items.slice();
        next.splice(to, 0, next.splice(from, 1)[0]);
        return next;
    };

})();

// tabs-drag-sorting.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderTabs = function (event, items) {
        const noUpdate = window.dash_clientside.no_update;
        const reordered = window.dash_clientside.docs.reorderDragItems(
            event,
            items,
            item => "tabs-draggable-" + item.key
        );
        if (reordered === noUpdate) return [noUpdate, noUpdate];
        return [
            reordered,
            {
                function: "tabs.draggableTabBar",
                options: {
                    idPrefix: "tabs-draggable-",
                    group: "tabs-draggable",
                    keys: reordered.map(item => item.key),
                },
            },
        ];
    };
})();

// dnd-sortable.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderSortableChildren = function (event, children, previous) {
        const noUpdate = window.dash_clientside.no_update;
        const next = window.dash_clientside.docs.reorderDragItems(
            event, children, item => item.props.sortableId,
        );
        const items = next === noUpdate ? noUpdate : next.map((item, index) =>
            item.props.index === index ? item : { ...item, props: { ...item.props, index } }
        );
        const order = items === noUpdate ? noUpdate : {
            revision: (previous && previous.revision || 0) + 1,
            ids: items.map(item => item.props.sortableId),
        };
        return [items, event ? JSON.stringify(event, null, 2) : noUpdate, order];
    };

})();

// listy-drag-sorting.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderListyItems = function (event, items) {
        const noUpdate = window.dash_clientside.no_update;
        const reordered = window.dash_clientside.docs.reorderDragItems(event, items, item => item.id);
        if (reordered === noUpdate) return noUpdate;
        return reordered.map((item, index) => {
            const child = item.children;
            if (!child || typeof child !== "object" || !child.props) {
                return item;
            }
            if (child.props.index === index) return item;
            return {
                ...item,
                children: { ...child, props: { ...child.props, index } },
            };
        });
    };

})();

// table-drag-rows.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderTableRows = function (event, rows) {
        const noUpdate = window.dash_clientside.no_update;
        const reordered = window.dash_clientside.docs.reorderDragItems(event, rows, row => row.key);
        if (reordered === noUpdate) return noUpdate;
        return reordered.map((row, index) => {
            const field = row.name && row.name.type === "Sortable" ? "name" : "sort";
            const sortable = row[field];
            if (!sortable || sortable.type !== "Sortable" || !sortable.props) {
                return row;
            }
            if (sortable.props.index === index) return row;
            return { ...row, [field]: { ...sortable, props: { ...sortable.props, index } } };
        });
    };

})();

(function () {
    var dacfuncs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
    dacfuncs.button = dacfuncs.button || {};
    dacfuncs.theme = dacfuncs.theme || {};
    dacfuncs.datePicker = dacfuncs.datePicker || {};
    dacfuncs.wave = dacfuncs.wave || {};
    dacfuncs.search = dacfuncs.search || {};
    dacfuncs.autoComplete = dacfuncs.autoComplete || {};
    dacfuncs.cascader = dacfuncs.cascader || {};
    dacfuncs.checkbox = dacfuncs.checkbox || {};
    dacfuncs.colorPicker = dacfuncs.colorPicker || {};
    dacfuncs.docs = dacfuncs.docs || {};

    function ApiTableCell(props) {
        var dac = window.dash_antd_components;
        var text = props.value == null ? "" : String(props.value);
        var _open = React.useState(false);
        var open = _open[0];
        var setOpen = _open[1];
        var closeTimer = React.useRef(null);

        var cancelClose = function () {
            if (closeTimer.current !== null) {
                window.clearTimeout(closeTimer.current);
                closeTimer.current = null;
            }
        };
        var scheduleClose = function () {
            cancelClose();
            closeTimer.current = window.setTimeout(function () {
                closeTimer.current = null;
                setOpen(false);
            }, 100);
        };
        var showTooltip = function (event) {
            var node = event.currentTarget;
            cancelClose();
            setOpen(node.scrollWidth > node.clientWidth + 1);
        };

        React.useEffect(function () {
            if (!open) return undefined;

            var popup = null;
            var frame = window.requestAnimationFrame(function () {
                popup = Array.from(document.querySelectorAll(".usage-api-table-tooltip")).find(function (node) {
                    return node.offsetParent !== null;
                });
                if (!popup) return;
                popup.addEventListener("mouseenter", cancelClose);
                popup.addEventListener("mouseleave", scheduleClose);
                if (popup.matches(":hover")) cancelClose();
            });

            return function () {
                window.cancelAnimationFrame(frame);
                if (!popup) return;
                popup.removeEventListener("mouseenter", cancelClose);
                popup.removeEventListener("mouseleave", scheduleClose);
            };
        }, [open]);

        React.useEffect(function () {
            return cancelClose;
        }, []);

        return React.createElement(
            dac.Tooltip,
            {
                title: text,
                open: open,
                placement: "topLeft",
                rootClassName: "usage-api-table-tooltip",
            },
            React.createElement(
                "span",
                {
                    className: "usage-api-table-cell",
                    onMouseEnter: showTooltip,
                    onMouseLeave: scheduleClose,
                    style: {
                        display: "block",
                        width: "100%",
                        minWidth: 0,
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                    },
                },
                text
            )
        );
    }

    dacfuncs.docs.apiTableCell = function (value) {
        return React.createElement(ApiTableCell, { value: value });
    };

    var reportedClientErrors = Object.create(null);
    window.dashAntdOnError = function (error) {
        var payload = error && typeof error === "object" ? error : {};
        var errorKey = [payload.code, payload.functionName, payload.message].join(":");
        if (reportedClientErrors[errorKey]) {
            return;
        }
        reportedClientErrors[errorKey] = true;

        window.setTimeout(function () {
            if (window.dash_clientside && typeof window.dash_clientside.set_props === "function") {
                window.dash_clientside.set_props("client-error", {
                    data: {
                        code: payload.code || "client-error",
                        functionName: payload.functionName || null,
                        message: payload.message || "Unknown client error",
                        source: payload.source || "dash-antd-components",
                        timestamp: Date.now(),
                    },
                });
            }
        }, 0);
    };

    dacfuncs.colorPicker.customText = function (color) {
        var label = document.documentElement.lang === "en-us" ? "Custom text" : "自定义文本";
        return label + " (" + color.toHexString() + ")";
    };

    dacfuncs.colorPicker.titlePanelRender = function (panel) {
        return React.createElement(
            window.dash_antd_components.Flex,
            { vertical: true, className: "custom-panel" },
            React.createElement(
                window.dash_antd_components.Text,
                {
                    style: {
                        display: "block",
                        fontSize: 12,
                        color: "var(--ant-color-text)",
                        lineHeight: "20px",
                        marginBottom: 8,
                    },
                },
                document.documentElement.lang === "en-us" ? "Color Picker" : "颜色选择器"
            ),
            panel
        );
    };

    dacfuncs.colorPicker.horizontalPanelRender = function (panel, info) {
        var components = info && info.components;
        if (!components || !components.Picker || !components.Presets) {
            return React.createElement(window.dash_antd_components.Flex, null, panel);
        }

        return React.createElement(
            window.dash_antd_components.Row,
            { justify: "space-between", wrap: false },
            React.createElement(
                window.dash_antd_components.Col,
                { span: 12 },
                React.createElement(components.Presets)
            ),
            React.createElement(window.dash_antd_components.Divider, {
                orientation: "vertical",
                style: { height: "auto" },
            }),
            React.createElement(
                window.dash_antd_components.Col,
                { flex: "auto" },
                React.createElement(components.Picker)
            )
        );
    };









    dacfuncs.cascader.lastLabel = function (labels) {
        return labels[labels.length - 1];
    };

    dacfuncs.cascader.displayWithCode = function (labels, selectedOptions) {
        return labels.map(function (label, index) {
            var option = selectedOptions[index] || {};
            if (index === labels.length - 1) {
                return React.createElement(
                    "span",
                    { key: option.value },
                    label,
                    " (",
                    React.createElement("a", null, option.code),
                    ")"
                );
            }
            return React.createElement("span", { key: option.value }, label, " / ");
        });
    };

    dacfuncs.cascader.optionWithValue = function (option) {
        return React.createElement(React.Fragment, null, option.label, " (", option.value, ")");
    };



    dacfuncs.cascader.loadData = function (selectedOptions, _options, context) {
        var target = selectedOptions[selectedOptions.length - 1];
        var source = context.props.options || [];
        var loading = source.map(function (option) {
            return option.value === target.value ? Object.assign({}, option, { loading: true }) : option;
        });
        window.dash_clientside.set_props(context.id, { options: loading });
        window.setTimeout(function () {
            var loaded = source.map(function (option) {
                if (option.value !== target.value) {
                    return option;
                }
                return Object.assign({}, option, {
                    loading: false,
                    children: [
                        { label: option.label + " 动态选项 1", value: "dynamic1" },
                        { label: option.label + " 动态选项 2", value: "dynamic2" },
                    ],
                });
            });
            window.dash_clientside.set_props(context.id, { options: loaded });
        }, 1000);
    };

    dacfuncs.cascader.popupRender = function (menus) {
        return React.createElement(
            "div",
            null,
            menus,
            React.createElement("div", {
                style: {
                    height: 1,
                    margin: 0,
                    background: "var(--ant-color-split)",
                },
            }),
            React.createElement("div", { style: { padding: 8, color: "var(--ant-color-text)" } }, "页脚内容并不短")
        );
    };





    dacfuncs.search.input = function () {
        return document.querySelector("#search-query input") || document.getElementById("search-query");
    };

    dacfuncs.search.panel = function () {
        return document.getElementById("search-results-panel");
    };

    dacfuncs.search.container = function () {
        return document.getElementById("search-container");
    };

    dacfuncs.search.isMobile = function () {
        return window.matchMedia("(max-width: 767px)").matches;
    };

    dacfuncs.search.setMobileOpen = function (open) {
        var container = dacfuncs.search.container();
        var breadcrumb = document.getElementById("page-header");
        var trigger = document.getElementById("search-button-mobile");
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
            window.dash_clientside.set_props("search-results-panel", { hidden: hidden });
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

    window.dash_clientside = Object.assign({}, window.dash_clientside, {
        docs: Object.assign({}, (window.dash_clientside && window.dash_clientside.docs) || {}, {
            searchShortcut: function (_id, suffix) {
                var platform = (navigator.userAgentData && navigator.userAgentData.platform) || navigator.platform || "";
                var isApple = /Mac|iPhone|iPad|iPod/i.test(platform);
                return Object.assign({}, suffix, {
                    props: Object.assign({}, suffix.props, {
                        children: isApple ? "\u2318 K" : "Ctrl K",
                        title: isApple ? "Command+K" : "Ctrl+K",
                    }),
                });
            },
            toggleSider: function (nClicks, collapsed) {
                if (!nClicks) {
                    return window.dash_clientside.no_update;
                }
                // set_props records the UI edit through Dash's native persistence.
                window.dash_clientside.set_props("sider", {collapsed: !Boolean(collapsed)});
            },
            toggleMobileSearch: function (nClicks, expanded) {
                if (!nClicks) {
                    return window.dash_clientside.no_update;
                }
                var nextExpanded = !Boolean(expanded);
                if (nextExpanded) {
                    dacfuncs.search.open();
                } else {
                    dacfuncs.search.close(true);
                }
                return nextExpanded;
            },
        }),
    });

    dacfuncs.search.items = function () {
        return Array.from(
            document.querySelectorAll(
                "#search-results .ant-menu-item:not(.ant-menu-item-disabled) [data-search-key]"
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
        window.dash_clientside.set_props("search-results", {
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
            var trigger = document.getElementById("search-button-mobile");
            if (trigger && trigger.contains(event.target)) {
                return;
            }
            if (container && !container.contains(event.target)) {
                dacfuncs.search.close(false);
            }
        });
        window.addEventListener("click", function (event) {
            if (event.target.closest("#search-results .ant-menu-item")) {
                window.setTimeout(function () {
                    dacfuncs.search.close(true);
                }, 0);
            }
        });
        window.addEventListener("resize", function () {
            var container = dacfuncs.search.container();
            var breadcrumb = document.getElementById("page-header");
            var trigger = document.getElementById("search-button-mobile");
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



    dacfuncs.breadcrumb = dacfuncs.breadcrumb || {};



    dacfuncs.dropdown = dacfuncs.dropdown || {};



    dacfuncs.menu = dacfuncs.menu || {};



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
            status = stepIndex < current ? "finish" : stepIndex === current ? props.status || "process" : "wait";
        }
        return React.createElement(
            context.components.Tooltip,
            {
                title: "step " + index + " status: " + status,
            },
            dot
        );
    };



    dacfuncs.tabs = dacfuncs.tabs || {};

    dacfuncs.tabs.indicatorSize = function (origin, options) {
        return Math.max(origin - options.subtract, 0);
    };

    dacfuncs.tabs.stickyTabBar = function (props, DefaultTabBar, options) {
        return React.createElement(
            "div",
            {
                style: {
                    position: "sticky",
                    top: options.offsetTop,
                    bottom: options.offsetBottom,
                    zIndex: 1
                },
            },
            React.createElement(
                DefaultTabBar,
                Object.assign({}, props, {
                    style: Object.assign({}, props.style, {
                        background: "var(--ant-color-bg-container)",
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
            React.createElement(DefaultTabBar, props, function (node) {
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
                            data: { key: tabKey },
                            asChild: true,
                            dropAnimation: null,
                            transition: { duration: 200, idle: false },
                            publishState: false,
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
            })
        );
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

        window.dash_clientside.set_props("config-provider", {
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
        return React.createElement(
            ant.Text,
            {
                type: "secondary",
            },
            document.documentElement.lang === "en-us" ? "Extra footer content" : "额外的页脚内容"
        );
    };

    dacfuncs.datePicker.disablePastDate = function (current) {
        return Boolean(current && current.endOf("day").valueOf() < Date.now());
    };

    dacfuncs.datePicker.disablePastMonth = function (current) {
        return Boolean(current && current.endOf("month").valueOf() < Date.now());
    };

    dacfuncs.datePicker.disabledDateTime = function () {
        return {
            disabledHours: function () {
                return Array.from({ length: 20 }, function (_, index) {
                    return index + 4;
                });
            },
            disabledMinutes: function () {
                return Array.from({ length: 30 }, function (_, index) {
                    return index + 30;
                });
            },
            disabledSeconds: function () {
                return [55, 56];
            },
        };
    };

    dacfuncs.datePicker.disabledRangeTime = function (_, type) {
        return {
            disabledHours: function () {
                return type === "start"
                    ? Array.from({ length: 20 }, function (_, index) {
                        return index + 4;
                    })
                    : [20, 21, 22, 23];
            },
            disabledMinutes: function () {
                return type === "start"
                    ? Array.from({ length: 30 }, function (_, index) {
                        return index + 30;
                    })
                    : Array.from({ length: 31 }, function (_, index) {
                        return index;
                    });
            },
            disabledSeconds: function () {
                return [55, 56];
            },
        };
    };

    dacfuncs.datePicker.disabled7Days = function (current, info) {
        var from = info && info.from;
        if (!from) {
            return false;
        }
        var minDate = from.add(-6, "day");
        var maxDate = from.add(6, "day");
        if (info.type === "year") {
            return current.year() < minDate.year() || current.year() > maxDate.year();
        }
        if (info.type === "month") {
            var month = current.year() * 12 + current.month();
            return month < minDate.year() * 12 + minDate.month() || month > maxDate.year() * 12 + maxDate.month();
        }
        return Math.abs(current.diff(from, "day")) >= 7;
    };

    dacfuncs.datePicker.disabled6Months = function (current, info) {
        var from = info && info.from;
        if (!from) {
            return false;
        }
        var minDate = from.add(-5, "month");
        var maxDate = from.add(5, "month");
        if (info.type === "year") {
            return current.year() < minDate.year() || current.year() > maxDate.year();
        }
        var month = current.year() * 12 + current.month();
        return month < minDate.year() * 12 + minDate.month() || month > maxDate.year() * 12 + maxDate.month();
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





    dacfuncs.masonry = dacfuncs.masonry || {};





    dacfuncs.masonry.removeItem = function (_event, options) {
        if (!window.dash_clientside || !window.dash_clientside.set_props) {
            return;
        }
        window.dash_clientside.set_props("masonry-remove-item", {
            data: { key: options.key, timestamp: Date.now() },
        });
    };



    dacfuncs.space = dacfuncs.space || {};
    dacfuncs.splitter = dacfuncs.splitter || {};
    dacfuncs.markdown = dacfuncs.markdown || {};

    dacfuncs.markdown.incompleteImage = function () {
        var ant = window.dash_antd_components;
        var Component = ant && ant.ImageSkeleton;
        return React.createElement(Component || "span", {
            active: true,
            "aria-hidden": true,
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
        var Component = ant && ant.NodeSkeleton;
        return React.createElement(Component || "span", {
            active: true,
            "aria-hidden": true,
            style: { display: "inline-block", width: 160, height: 24 },
        });
    };

    dacfuncs.markdown.incompleteHtml = function () {
        var ant = window.dash_antd_components;
        var Component = ant && ant.NodeSkeleton;
        return React.createElement(Component || "span", {
            active: true,
            "aria-hidden": true,
            style: { display: "inline-block", width: 320, height: 96 },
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

})();
