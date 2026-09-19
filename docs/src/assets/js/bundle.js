/* BEGIN GENERATED DEMO FUNCTIONS */
// alert-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.alert = dacfuncs.alert || {};

dacfuncs.alert.semanticStyles = function (info) {
    const type = info && info.props ? info.props.type : undefined;
    if (type === "success") {
        return {
            root: {
                backgroundColor: "var(--ant-color-success-bg)",
                borderColor: "var(--ant-color-success-border)"
            },
            icon: { color: "var(--ant-color-success)" }
        };
    }
    return {};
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

// calendar-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.semanticStyles = function (info) {
    return {
        root: {
            width: 320,
            border: "2px solid var(--ant-color-primary-border)",
            borderRadius: 8,
            background: "var(--ant-color-primary-bg)"
        },
        header: { background: "var(--ant-color-fill-quaternary)" }
    };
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

// card-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.card = dacfuncs.card || {};

dacfuncs.card.semanticStyles = function (info) {
    var outlined = !info || !info.props || info.props.variant !== "borderless";
    return {
        root: {
            width: 300,
            borderColor: outlined ? "var(--ant-color-primary-border)" : "transparent",
            borderRadius: 8,
            boxShadow: "0 2px 8px var(--ant-color-fill-secondary)"
        },
        title: {
            color: "var(--ant-color-primary-text)",
            fontSize: 16,
            fontWeight: 500
        },
        extra: { color: "var(--ant-color-primary-text)" }
    };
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

// collapse-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.collapse = dacfuncs.collapse || {};

dacfuncs.collapse.semanticStyles = function (info) {
    if (!info || !info.props || info.props.size !== "large") return {};
    return {
        root: {
            backgroundColor: "var(--ant-color-bg-container)",
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: "var(--ant-border-radius-lg)"
        },
        header: {
            backgroundColor: "var(--ant-color-primary-bg)",
            padding: "12px 16px",
            color: "var(--ant-color-text)"
        }
    };
};
})();

// descriptions-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.descriptions = dacfuncs.descriptions || {};

dacfuncs.descriptions.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "large") {
        return {
            root: {
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: "var(--ant-border-radius)"
            },
            label: { color: "var(--ant-color-primary-text)" },
            content: { color: "var(--ant-color-text)" }
        };
    }
    return {};
};
})();

// drawer-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.drawer = dacfuncs.drawer || {};

dacfuncs.drawer.semanticStyles = function (info) {
    const hasFooter = Boolean(info && info.props && info.props.footer);
    if (!hasFooter) {
        return {};
    }
    return {
        header: {
            padding: 16,
            borderBottomColor: "var(--ant-color-border-secondary)"
        },
        body: {
            padding: 16,
            backgroundColor: "var(--ant-color-fill-quaternary)"
        },
        footer: {
            padding: 16,
            backgroundColor: "var(--ant-color-bg-container)"
        }
    };
};
})();

// empty-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.empty = dacfuncs.empty || {};

dacfuncs.empty.semanticStyles = function (info) {
    if (info && info.props && info.props.description) {
        return {
            root: {
                background: "var(--ant-color-primary-bg)",
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: "var(--ant-border-radius)"
            },
            description: {
                color: "var(--ant-color-primary-text)",
                fontWeight: 600
            },
            image: { filter: "hue-rotate(180deg)" }
        };
    }
    return {};
};
})();

// form-dependencies
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.confirmPasswordRule = function (form) {
    return {
        validator: function (_, value) {
            if (!value || form.getFieldValue("password") === value) {
                return Promise.resolve();
            }
            return Promise.reject(new Error("The passwords do not match"));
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

// image-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.image = dacfuncs.image || {};

dacfuncs.image.semanticStyles = function (info) {
    if (info && info.props && info.props.preview) {
        return {
            root: {
                border: "2px solid var(--ant-color-primary)",
                borderRadius: 8,
                padding: 4,
                transition: "all 0.3s ease"
            },
            image: {
                borderRadius: 4,
                filter: "grayscale(50%)"
            }
        };
    }
    return {};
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

// input-number-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.inputNumber = dacfuncs.inputNumber || {};

dacfuncs.inputNumber.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "large") {
        return {
            root: {
                backgroundColor: "color-mix(in srgb, var(--ant-color-bg-container) 50%, transparent)",
                borderColor: "#722ed1"
            }
        };
    }
    return {};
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

// input-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.input = dacfuncs.input || {};

dacfuncs.input.semanticStyles = function () {
    return {
        root: {
            borderColor: "#696fc7",
            boxShadow: "0 0 0 3px color-mix(in srgb, #696fc7 25%, transparent)"
        }
    };
};

dacfuncs.input.textAreaStyles = function (info) {
    return info && info.props && info.props.showCount
        ? {
              root: { borderColor: "#52c41a" },
              textarea: { resize: "none" },
              count: { color: "#52c41a" }
          }
        : {};
};

dacfuncs.input.passwordStyles = function () {
    return { root: { borderColor: "#fa8c16" } };
};

dacfuncs.input.otpStyles = function () {
    return {
        root: { borderWidth: 0 },
        input: { borderColor: "#597ef7", width: 32 }
    };
};

dacfuncs.input.searchStyles = function () {
    return {
        root: { color: "#1677ff", borderWidth: 0 },
        input: { color: "#1677ff", borderColor: "#1677ff" },
        button: {
            root: { color: "#1677ff", borderColor: "#1677ff" },
            icon: { color: "#1677ff" }
        }
    };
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

// listy-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.listy = dacfuncs.listy || {};

dacfuncs.listy.semanticStyles = function() {
  return {
    root: { borderColor: 'var(--ant-color-primary-border)' },
    groupHeader: {
      color: 'var(--ant-color-primary-text)',
      background: 'var(--ant-color-primary-bg)'
    },
    item: { minHeight: 48 }
  };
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
    var preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
    var message = preferences && preferences.locale === "en-us"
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

// mentions-style-class
(function () {
window.dashAntdFunctions = window.dashAntdFunctions || {};
window.dashAntdFunctions.mentions = window.dashAntdFunctions.mentions || {};

window.dashAntdFunctions.mentions.semanticStyles = function (info) {
    if (info && info.props && info.props.variant === "filled") {
        return {
            root: { border: "1px solid var(--ant-color-purple)" },
            popup: { border: "1px solid var(--ant-color-purple)" }
        };
    }
    return {};
};
})();

// message-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.message = dacfuncs.message || {};

var messageDefaultStyles = {
    root: {
        backgroundColor: "#f6ffed",
        border: "2px solid #95de64",
        borderRadius: 16,
        boxShadow: "4px 4px 0 #d9f7be"
    },
    icon: {
        color: "#237804"
    },
    title: {
        color: "#237804",
        fontWeight: 600
    }
};

dacfuncs.message.semanticStyles = function (info) {
    if (info.props.type === "error") {
        return {
            root: {
                ...messageDefaultStyles.root,
                backgroundColor: "#fff2f0",
                borderColor: "#ffccc7",
                boxShadow: "4px 4px 0 #ffccc7"
            },
            icon: {
                color: "#cf1322"
            },
            title: {
                color: "#cf1322",
                fontWeight: 600
            }
        };
    }
    return messageDefaultStyles;
};
})();

// modal-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.modal = dacfuncs.modal || {};

dacfuncs.modal.semanticClassNames = function () {
    return {
        container: "border border-dashed border-[var(--ant-color-success)]"
    };
};

dacfuncs.modal.semanticStyles = function () {
    return {
        title: { color: "var(--ant-color-success)" },
        body: { background: "var(--ant-color-success-bg)" }
    };
};
})();

// notification-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.notification = dacfuncs.notification || {};

dacfuncs.notification.semanticClassNames = function () {
    return {
        root: "notification-semantic-function-root",
        title: "notification-semantic-function-title"
    };
};

dacfuncs.notification.semanticStyles = function (info) {
    const success = info && info.props && info.props.type === "success";
    return {
        root: {
            border: "2px dashed " + (
                success ? "var(--ant-color-success)" : "var(--ant-color-primary)"
            )
        },
        title: {
            color: success ? "var(--ant-color-success)" : "var(--ant-color-primary)"
        }
    };
};
})();

// pagination-custom-size-changer
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.pagination = dacfuncs.pagination || {};

dacfuncs.pagination.sizeChanger = function (props) {
    return React.createElement(
        "select",
        {
            value: props.value,
            disabled: props.disabled,
            className: props.className,
            "aria-label": "每页条目数",
            onChange: function (event) {
                props.onChange(Number(event.target.value));
            }
        },
        [10, 20, 50, 100].map(function (value) {
            return React.createElement("option", {key: value, value: value}, value + " 条/页");
        })
    );
};
})();

// popconfirm-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.popconfirm = dacfuncs.popconfirm || {};

dacfuncs.popconfirm.semanticClassNames = function () {
    return {
        root: "popconfirm-semantic-function-root",
        container: "popconfirm-semantic-function-container"
    };
};

dacfuncs.popconfirm.semanticStyles = function () {
    return {
        container: {
            border: "2px dashed var(--ant-color-success)",
            boxShadow: "var(--ant-box-shadow-secondary)"
        },
        title: { color: "var(--ant-color-success)" }
    };
};
})();

// popover-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.popover = dacfuncs.popover || {};

dacfuncs.popover.semanticClassNames = function () {
    return {
        root: "popover-semantic-function-root",
        container: "popover-semantic-function-container"
    };
};

dacfuncs.popover.semanticStyles = function () {
    return {
        container: {
            border: "2px dashed var(--ant-color-success)",
            boxShadow: "var(--ant-box-shadow-secondary)"
        },
        title: { color: "var(--ant-color-success)" }
    };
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

// progress-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.progress = dacfuncs.progress || {};

dacfuncs.progress.semanticStyles = function (info) {
    var active = info && info.props && info.props.status === "active";
    return {
        root: {
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: "var(--ant-border-radius)",
            padding: 16
        },
        track: {
            boxShadow: active ? "0 0 0 2px var(--ant-color-primary-bg)" : "none"
        },
        indicator: {
            color: "var(--ant-color-text)"
        }
    };
};
})();

// qr-code-semantic-style
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.qrCode = dacfuncs.qrCode || {};

dacfuncs.qrCode.semanticClassNames = function () {
    return { root: "qr-code-semantic-function-root", cover: "qr-code-semantic-cover" };
};

dacfuncs.qrCode.semanticStyles = function () {
    return {
        root: {
            border: "2px dashed var(--ant-color-success)",
            borderRadius: 8
        },
        cover: { color: "var(--ant-color-success)" }
    };
};
})();

// radio-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.radio = dacfuncs.radio || {};

dacfuncs.radio.semanticClassNames = function (info) {
    var checked = Boolean(info && info.props && info.props.checked);
    return {
        root: "rounded-md",
        icon: checked
            ? "border-[var(--ant-color-warning)] bg-[var(--ant-color-warning)]"
            : "border-[var(--ant-color-warning)]",
        label: checked
            ? "font-bold text-[var(--ant-color-warning)]"
            : "font-bold text-[var(--ant-color-text-disabled)]"
    };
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
dacfuncs.result = dacfuncs.result || {};

dacfuncs.result.semanticClassNames = function (info) {
    var status = info && info.props ? info.props.status : "info";
    return {
        root: "rounded border border-[var(--ant-color-border)]",
        title: status === "success" ? "font-semibold" : ""
    };
};

dacfuncs.result.semanticStyles = function (info) {
    var status = info && info.props ? info.props.status : "info";
    return {
        root: {
            background: "var(--ant-color-bg-container)"
        },
        body: {
            borderRadius: "var(--ant-border-radius)",
            background: status === "success"
                ? "var(--ant-color-success-bg)"
                : "var(--ant-color-info-bg)"
        }
    };
};
})();

// segmented-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.segmented = dacfuncs.segmented || {};

dacfuncs.segmented.semanticStyles = function (info) {
    var vertical = Boolean(info && info.props && info.props.vertical);
    return vertical ? {
        root: {
            width: 112,
            padding: 4,
            border: "1px solid var(--ant-color-primary-border)"
        },
        icon: { color: "var(--ant-color-primary)" },
        item: { textAlign: "start" }
    } : {};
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
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.popupRender = function (menu) {
    return React.createElement(
        "div",
        null,
        menu,
        React.createElement(
            "div",
            { style: { borderTop: "1px solid var(--ant-color-split)", marginTop: 8, padding: "8px 12px 4px" } },
            "自定义页脚"
        )
    );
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

// select-option-render
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.optionRender = function (option) {
    var dac = window.dash_antd_components;
    var data = option && option.data ? option.data : {};
    return React.createElement(
        dac.Flex,
        { align: "center", gap: "small" },
        React.createElement(dac.Text, null, data.emoji),
        React.createElement(dac.Text, null, data.label + " (" + data.desc + ")")
    );
};
})();

// select-search-filter-option
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.filterOption = function (input, option) {
    return String((option && option.label) || "").toLowerCase().includes(String(input || "").toLowerCase());
};
})();

// select-search-sort
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.filterSort = function (optionA, optionB) {
    return String((optionA && optionA.label) || "").toLowerCase().localeCompare(
        String((optionB && optionB.label) || "").toLowerCase()
    );
};
})();

// select-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.select = dacfuncs.select || {};

dacfuncs.select.semanticStyles = function (info) {
    if (info && info.props && info.props.variant === "filled") {
        return {
            prefix: { color: "var(--ant-purple)" },
            suffix: { color: "var(--ant-purple)" },
            popup: { root: { border: "1px solid var(--ant-purple)" } }
        };
    }
    return {};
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

dacfuncs.s2.percentFormatter = function (value) {
    var number = Number(value);
    if (!Number.isFinite(number)) return String(value);
    return `${number}${number === 0 ? '' : '%'}`;
};

dacfuncs.s2.signedPercentFormatter = function (value) {
    var number = Number(value);
    if (!Number.isFinite(number)) return String(value);
    return `${number > 0 ? '+' : ''}${number}${number === 0 ? '' : '%'}`;
};

dacfuncs.s2.growthText = function (value, _cellInfo, _cell, _options, context) {
    var number = Number(value);
    if (!Number.isFinite(number) || number === 0) return {};
    return { fill: number > 0 ? context.token.colorError : context.token.colorSuccess };
};

dacfuncs.s2.proportionBackground = function (value) {
    var colors = ['#b8e1ff', '#b4d3fb', '#7daaff', '#5b8ff9', '#3d76dd', '#085ec0', '#0756ae', '#0047a5', '#00318a', '#001d70'];
    return { fill: colors[Math.min(9, Math.max(0, Math.floor(Number(value) / 10)))] };
};

dacfuncs.s2.proportionText = function (value) { return { fill: Number(value) >= 50 ? '#fff' : '#182230' }; };

dacfuncs.s2.deltaBackground = function (value) {
    var colors = ['#3e906d', '#70c479', '#96d4a4', '#bee2bc', '#eee5e5', '#f3bba1', '#ee9a77', '#eb7b55', '#e65b37', '#d63d21'];
    return { fill: colors[Math.min(9, Math.max(0, Math.floor((Number(value) + 50) / 10)))] };
};

dacfuncs.s2.deltaText = function (value) { return { fill: Number(value) >= 20 ? '#fff' : '#182230' }; };

dacfuncs.s2.populationTooltip = function (cell, defaultOptions, options, context) {
    var token = context.token;
    var meta = cell && cell.getMeta ? cell.getMeta() : {};
    var fieldValue = meta.fieldValue !== undefined ? meta.fieldValue : meta.value;
    var root = document.createElement('div');
    root.style.minWidth = '280px'; root.style.maxWidth = '520px'; root.style.padding = '12px';
    root.style.boxSizing = 'border-box'; root.style.overflow = 'hidden'; root.style.borderRadius = `${token.borderRadiusSM}px`;
    root.style.color = token.colorText; root.style.background = token.colorBgElevated; root.style.fontFamily = token.fontFamily;
    root.style.fontSize = `${token.fontSizeSM}px`;
    var addText = function (parent, text, style) {
        var node = document.createElement('div'); node.textContent = String(text); Object.assign(node.style, style || {}); parent.appendChild(node); return node;
    };
    var addDivider = function () {
        var divider = document.createElement('div'); divider.style.borderTop = `1px solid ${token.colorSplit}`; divider.style.margin = '8px -12px'; root.appendChild(divider);
    };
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
            if (cell.spreadsheet && cell.spreadsheet.interaction) cell.spreadsheet.interaction.mergeCells();
            context.emit('tooltip:action', { action: 'merge', cell: context.normalizeCell(cell) });
        });
        root.appendChild(actions);
        addText(root, fieldValue.label, { fontWeight: String(token.fontWeightStrong), marginBottom: '8px' });
        fieldValue.values.forEach(function (item) {
            var row = document.createElement('div'); row.style.display = 'grid'; row.style.gridTemplateColumns = 'minmax(120px, 1fr) auto'; row.style.gap = '16px'; row.style.padding = '3px 0';
            addText(row, item[0], { color: token.colorTextSecondary });
            addText(row, `${item[1]} | ${options.ratioLabel}: ${item[2]} | ${options.deltaLabel}: ${item[3]}`, { textAlign: 'right' }); root.appendChild(row);
        });
        addDivider(); addText(root, options.mergeHint, { color: token.colorTextTertiary, fontSize: `${token.fontSizeSM}px` }); return root;
    }
    var tooltipData = defaultOptions && defaultOptions.data ? defaultOptions.data : {};
    var tooltipTitle = tooltipData.headInfo && tooltipData.headInfo.name ? tooltipData.headInfo.name : options.detailTitle;
    addText(root, tooltipTitle, { color: token.colorTextSecondary, lineHeight: `${token.lineHeightSM}`, whiteSpace: 'nowrap' });
    addDivider();
    var details = Array.isArray(tooltipData.details) ? tooltipData.details : [];
    var addDetail = function (name, value) {
        var row = document.createElement('div');
        Object.assign(row.style, { display: 'grid', gridTemplateColumns: 'minmax(80px, 1fr) auto', gap: '24px', alignItems: 'center', lineHeight: `${token.lineHeight}` });
        addText(row, name, { color: token.colorTextSecondary });
        addText(row, value, { color: token.colorText, textAlign: 'right' });
        root.appendChild(row);
    };
    if (details.length) {
        details.forEach(function (detail) {
            addDetail(detail.name, detail.value);
        });
    } else {
        var query = Object.assign({}, meta.rowQuery || {}, meta.colQuery || {});
        Object.keys(query).filter(function (key) { return !key.startsWith('$$'); }).forEach(function (key) {
            addDetail(key, query[key]);
        });
        addDetail(meta.valueField || meta.field || options.detailTitle, cell && cell.getActualText ? cell.getActualText() : fieldValue);
    }
    return root;
};

dacfuncs.s2.comparisonDataCell = function () {
    var args = Array.from(arguments); var context = args[args.length - 1]; var viewMeta = args[0]; var spreadsheet = args[1];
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
    var args = Array.from(arguments); var context = args[args.length - 1]; var node = args[0]; var spreadsheet = args[1]; var rest = args.slice(2, -2);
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

// slider-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.slider = dacfuncs.slider || {};

dacfuncs.slider.verticalStyles = function (info) {
    var props = info && info.props || {};
    if (!props.vertical && props.orientation !== "vertical") {
        return {};
    }
    return {
        root: { height: 300 },
        track: { backgroundImage: "linear-gradient(180deg, #722cc0, #722ed1)" },
        handle: { borderColor: "#722ed1", boxShadow: "0 2px 8px #722ed1" }
    };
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

// spin-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.spin = dacfuncs.spin || {};

dacfuncs.spin.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "small") {
        return {
            indicator: { color: "var(--ant-color-success)" },
            description: { color: "var(--ant-color-text-secondary)" }
        };
    }
    return {};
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

// statistic-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.statistic = dacfuncs.statistic || {};

dacfuncs.statistic.semanticStyles = function (info) {
    var value = Number(info && info.props ? info.props.value : 0);
    if (!(Number.isFinite(value) && value < 0)) {
        return {};
    }
    return {
        root: {
            border: "2px dashed var(--ant-color-border)",
            borderRadius: 8,
            padding: 16
        },
        title: { color: "var(--ant-color-error-text)" },
        content: { color: "var(--ant-color-error)" },
        value: {
            backgroundColor: "var(--ant-color-error-bg)",
            borderRadius: 4,
            paddingInline: 6,
            userSelect: "none"
        }
    };
};
})();

// switch-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.switch = dacfuncs.switch || {};

dacfuncs.switch.semanticStyles = function (info) {
    var isSmall = Boolean(info && info.props && info.props.size === "small");
    return {
        root: {
            backgroundColor: isSmall
                ? "var(--ant-color-warning)"
                : "var(--ant-color-success)"
        },
        content: {
            fontWeight: 600
        },
        indicator: {
            boxShadow: "var(--ant-box-shadow-secondary)"
        }
    };
};
})();

// table-basic
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.renderName = function (text) {
    return React.createElement("a", { href: "#table-basic" }, text);
};

dacfuncs.table.renderTags = function (tags) {
    return React.createElement(
        window.dash_antd_components.Flex,
        { gap: "small", align: "center", wrap: true },
        (tags || []).map(function (tag) {
            return React.createElement(
                "span",
                { key: String(tag) },
                React.createElement(
                    window.dash_antd_components.Tag,
                    { color: tag === "loser" ? "volcano" : (tag.length > 5 ? "geekblue" : "green") },
                    String(tag).toUpperCase()
                )
            );
        })
    );
};

dacfuncs.table.renderActions = function (_, record) {
    return React.createElement(
        window.dash_antd_components.Space,
        { size: "medium" },
        React.createElement("a", null, "邀请 " + record.name),
        React.createElement("a", null, "删除")
    );
};
})();

// table-bordered
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.footer = function (currentPageData) {
    return "当前页共 " + currentPageData.length + " 条数据";
};
})();

// table-column-components
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.compareAge = function (left, right) {
    return Number(left.age || 0) - Number(right.age || 0);
};
})();

// table-controlled-filter-sorter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.filterAddress = function (value, record) {
    return String(record.address || "").indexOf(String(value)) === 0;
};
})();

// table-custom-ellipsis
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.renderTooltip = function (value) {
    return React.createElement(window.dash_antd_components.Tooltip, { title: value }, value);
};
})();

// table-expand
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.expandedRow = function (record) {
    return React.createElement(
        "p",
        { style: { margin: 0 } },
        "姓名：", record.name, "；住址：", record.address
    );
};

dacfuncs.table.rowExpandable = function (record) {
    return Number(record.age || 0) !== 42;
};
})();

// table-filter-search
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.filterName = function (value, record) {
    return String(record.name || "").indexOf(String(value)) === 0;
};

dacfuncs.table.filterSearch = function (input, item) {
    return String(item.text || "").toLowerCase().indexOf(String(input || "").toLowerCase()) >= 0;
};
})();

// table-fixed-columns
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.renderAction = function () {
    return React.createElement("a", { href: "#table-fixed-columns" }, "操作");
};
})();

// table-merged-cells
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.mergeNameCell = function (_, index) {
    return index === 0 ? { rowSpan: 2 } : (index === 1 ? { rowSpan: 0 } : {});
};

dacfuncs.table.mergeAddressCell = function (_, index) {
    return index === 3 ? { colSpan: 0 } : {};
};
})();

// table-multiple-sorter
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.compareName = function (left, right) {
    return String(left.name || "").localeCompare(String(right.name || ""));
};

dacfuncs.table.compareAddress = function (left, right) {
    return String(left.address || "").localeCompare(String(right.address || ""));
};
})();

// table-nested
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.nestedTable = function (record) {
    return React.createElement(
        window.dash_antd_components.Table,
        {
            size: "small",
            pagination: false,
            columns: [
                { title: "日期", dataIndex: "date", key: "date" },
                { title: "名称", dataIndex: "name", key: "name" },
                { title: "状态", dataIndex: "status", key: "status" }
            ],
            dataSource: [
                { key: record.key + "-1", date: "2026-08-01", name: record.name, status: "已完成" },
                { key: record.key + "-2", date: "2026-08-02", name: record.name, status: "处理中" }
            ]
        }
    );
};
})();

// table-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.table = dacfuncs.table || {};

dacfuncs.table.semanticStyles = function (info) {
    var bordered = Boolean(info && info.props && info.props.bordered);
    return {
        root: {
            border: "1px solid var(--ant-color-border-secondary)",
            borderRadius: "var(--ant-border-radius-lg)",
            overflow: "hidden"
        },
        header: {
            cell: {
                background: bordered
                    ? "var(--ant-color-primary-bg)"
                    : "var(--ant-color-fill-alter)"
            }
        },
        body: {
            wrapper: { background: "var(--ant-color-bg-container)" }
        }
    };
};
})();

// tabs-overflow-popup
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

dacfuncs.tabs.popupRender = function (menu, _info, options) {
    return React.createElement(
        "div",
        {style: {minWidth: 180}},
        React.createElement(
            "div",
            {
                style: {
                    padding: "8px 12px",
                    color: "var(--ant-color-text-secondary)",
                    borderBottom: "1px solid var(--ant-color-border-secondary)"
                }
            },
            options.title
        ),
        menu
    );
};
})();

// tag-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tag = dacfuncs.tag || {};

dacfuncs.tag.semanticClassNames = function () {
    return { root: "font-semibold" };
};

dacfuncs.tag.semanticStyles = function () {
    return {
        root: {
            borderColor: "var(--ant-color-purple-border)",
            color: "var(--ant-color-purple-text)",
            background: "var(--ant-color-purple-bg)"
        }
    };
};

dacfuncs.tag.groupClassNames = function () {
    return { root: "gap-2" };
};

dacfuncs.tag.groupStyles = function () {
    return {
        root: {
            padding: 8,
            border: "1px dashed var(--ant-color-border)",
            borderRadius: "var(--ant-border-radius)"
        }
    };
};
})();

// time-picker-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.timePicker = dacfuncs.timePicker || {};

dacfuncs.timePicker.semanticClassNames = () => ({
    root: "w-[150px]"
});

dacfuncs.timePicker.semanticStyles = info => {
    if (!info || !info.props || info.props.size !== "large") return {};
    return {
        root: { borderColor: "var(--ant-purple-6)" },
        suffix: { color: "var(--ant-purple-6)" },
        popup: {
            container: {
                border: "1px solid var(--ant-purple-6)",
                borderRadius: 8
            }
        }
    };
};
})();

// timeline-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.timeline = dacfuncs.timeline || {};

dacfuncs.timeline.semanticStyles = function (info) {
    if (!info || !info.props || info.props.orientation !== "vertical") return {};
    return {
        root: {
            padding: "10px 6px",
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: "var(--ant-border-radius)"
        },
        itemIcon: {
            borderColor: "var(--ant-color-primary)"
        }
    };
};
})();

// tooltip-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tooltip = dacfuncs.tooltip || {};

dacfuncs.tooltip.semanticStyles = function (info) {
    if (!info || !info.props || info.props.arrow) return {};
    return {
        container: {
            backgroundColor: "var(--ant-color-primary)",
            padding: 12,
            color: "var(--ant-color-text-light-solid)",
            borderRadius: "var(--ant-border-radius)"
        }
    };
};
})();

// tour-actions
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.actions = function (originNode, info) {
    return React.createElement(
        "span",
        null,
        originNode,
        React.createElement(
            "span",
            {
                style: {
                    marginInlineStart: 8,
                    color: "var(--ant-color-text-secondary)",
                    fontSize: 12
                }
            },
            "Step " + (info.current + 1)
        )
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

// tour-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.semanticStyles = function () {
    return {
        section: {
            border: "1px dashed var(--ant-color-warning-border)",
            background: "var(--ant-color-bg-elevated)"
        },
        title: { color: "var(--ant-color-warning-text)" },
        description: { color: "var(--ant-color-text-secondary)" }
    };
};
})();

// transfer-advanced
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.renderDescription = function (item) {
    return String(item.title) + "-" + String(item.description);
};

dacfuncs.transfer.renderFooter = function (_, info) {
    var direction = info && info.direction === "left" ? "源列表" : "目标列表";
    return React.createElement(
        "div",
        { style: { padding: "8px 12px", color: "var(--ant-color-text-secondary)" } },
        direction + "底部"
    );
};
})();

// transfer-custom-item
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.renderItem = function (item) {
    return React.createElement(
        "span",
        {
            className: "text-[var(--ant-color-text)]",
        },
        String(item.title) + " - " + String(item.description)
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

// transfer-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.transfer = dacfuncs.transfer || {};

dacfuncs.transfer.warningStyles = function (info) {
    if (info && info.props && info.props.status === "warning") {
        return {
            section: {
                backgroundColor: "var(--ant-color-warning-bg)",
                borderColor: "var(--ant-color-warning-border)"
            },
            header: {
                color: "var(--ant-color-warning-text)",
                fontWeight: "normal"
            }
        };
    }
    return {};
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
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.treeSelect = dacfuncs.treeSelect || {};

dacfuncs.treeSelect.semanticStyles = function (info) {
    if (info.props.size === "medium") {
        return {
            suffix: { color: "var(--ant-color-primary)" },
            popup: { item: { color: "var(--ant-color-primary-text)" } }
        };
    }
    return {};
};
})();

// tree-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.semanticStyles = function () {
    return {
        root: {
            padding: "var(--ant-padding-sm)",
            borderRadius: "var(--ant-border-radius-lg)",
            border: "1px solid var(--ant-color-primary-border)",
            background: "var(--ant-color-primary-bg)"
        }
    };
};
})();

// tree-switcher-icon
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tree = dacfuncs.tree || {};

dacfuncs.tree.switcherIcon = function (nodeProps) {
    return React.createElement(window.dash_antd_components.Icon, {
        icon: nodeProps && nodeProps.expanded ? "minus-square-outlined" : "plus-square-outlined"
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

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.previewFile = function () {
    return Promise.resolve(
        "data:image/svg+xml;charset=UTF-8," +
        encodeURIComponent(
            '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="120">' +
            '<rect width="100%" height="100%" fill="#1677ff"/>' +
            '<text x="50%" y="50%" fill="white" text-anchor="middle" dominant-baseline="middle">Preview</text>' +
            '</svg>'
        )
    );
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
            group: "upload-file-list",
            data: { uid: file.uid },
            style: { cursor: "move" }
        },
        originNode
    );
};
})();

// upload-style-class
(function () {
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.semanticStyles = function (info) {
    if (!info || !info.props || !info.props.multiple) {
        return {};
    }
    return {
        root: { border: "1px solid var(--ant-color-primary)", borderRadius: 6, padding: 12 },
        item: {
            borderRadius: 2,
            backgroundColor: "var(--ant-color-fill-tertiary)",
            height: 30
        },
        trigger: {
            backgroundColor: "var(--ant-color-primary-bg)",
            padding: 8,
            borderRadius: 4
        }
    };
};
})();
/* END GENERATED DEMO FUNCTIONS */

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
                window.dash_clientside.set_props("usage-client-error", {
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

    dacfuncs.colorPicker.semanticClassNames = function (info) {
        return {
            root: info && info.props && info.props.disabled ? "opacity-50" : "font-semibold",
        };
    };

    dacfuncs.colorPicker.semanticStyles = function () {
        return {
            root: {
                border: "1px solid var(--ant-color-primary-border)",
                borderRadius: 6,
                padding: 8,
                background: "var(--ant-color-primary-bg)",
            },
            description: {
                color: "var(--ant-color-primary-text)",
            },
        };
    };

    dacfuncs.autoComplete.caseInsensitive = function (inputValue, option) {
        return String((option && option.value) || "")
            .toUpperCase()
            .includes(String(inputValue || "").toUpperCase());
    };

    dacfuncs.autoComplete.semanticStyles = function (info) {
        if (info && info.props && info.props.variant === "filled") {
            return {
                popup: {
                    root: {
                        borderWidth: 1,
                        borderColor: "var(--ant-color-border)",
                    },
                    list: { backgroundColor: "var(--ant-color-bg-elevated)" },
                    listItem: { color: "var(--ant-color-text)" },
                },
            };
        }
        return {};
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

    dacfuncs.cascader.filter = function (inputValue, path) {
        return path.some(function (option) {
            return String(option.label || "")
                .toLowerCase()
                .includes(String(inputValue || "").toLowerCase());
        });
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

    dacfuncs.cascader.semanticStyles = function (info) {
        if (info && info.props && info.props.variant === "filled") {
            return {
                prefix: { color: "var(--ant-color-primary)" },
                suffix: { color: "var(--ant-color-primary)" },
                popup: { listItem: { color: "var(--ant-color-primary)" } },
            };
        }
        return {};
    };

    dacfuncs.checkbox.semanticClassNames = function (info) {
        var checked = Boolean(info && info.props && info.props.checked);
        return {
            root: "rounded-md",
            icon: checked
                ? "border-[var(--ant-color-warning)] bg-[var(--ant-color-warning)]"
                : "border-[var(--ant-color-warning)]",
            label: checked
                ? "font-bold text-[var(--ant-color-warning)]"
                : "font-bold text-[var(--ant-color-text-disabled)]",
        };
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

    window.dash_clientside = Object.assign({}, window.dash_clientside, {
        docs: Object.assign({}, (window.dash_clientside && window.dash_clientside.docs) || {}, {
            toggleSider: function (nClicks, collapsed) {
                if (!nClicks) {
                    return window.dash_clientside.no_update;
                }
                return !Boolean(collapsed);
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
            })
        );
    };

    dacfuncs.tabs.semanticStyles = function (info) {
        if (info && info.props && info.props.type === "card") {
            return {
                root: {
                    backgroundColor: "var(--ant-color-fill-quaternary)",
                    borderColor: "var(--ant-color-border)",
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
                type: "secondary",
            },
            preferences && preferences.locale === "en-us" ? "Extra footer content" : "额外的页脚内容"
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

    dacfuncs.datePicker.semanticClassNames = function () {
        return {
            root: "w-52",
        };
    };

    dacfuncs.datePicker.semanticStyles = function (info) {
        return {
            root: {
                borderColor:
                    info && info.props && info.props.size === "large"
                        ? "var(--ant-purple-6)"
                        : "var(--ant-color-primary)",
            },
            input: {
                fontStyle: "italic",
            },
            popup: {
                container: {
                    border: "1px solid var(--ant-color-primary-border)",
                    borderRadius: 8,
                },
            },
        };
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
            return {
                root: "divider-function-root",
                rail: "!border-blue-500",
                content: "text-blue-600",
            };
        }
        return {
            root: "divider-function-root",
            rail: "!border-slate-400",
            content: "text-slate-600",
        };
    };

    dacfuncs.divider.styles = function (info) {
        if (info && info.props && info.props.size === "small") {
            return {
                root: { opacity: 0.6, cursor: "default" },
                rail: { borderColor: "#1677ff" },
                content: { color: "#1677ff" },
            };
        }
        return {
            root: { backgroundColor: "#fafafa" },
            rail: { borderColor: "#d9d9d9" },
            content: { color: "#595959" },
        };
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
