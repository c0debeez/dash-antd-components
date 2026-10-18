var dacfuncs = (window.dashAntdFunctions = window.dashAntdFunctions || {});

dacfuncs.testFormList = function () {
    return React.createElement("div", { className: "test-form-list-content" }, "FormList");
};

dacfuncs.testBeforeUpload = function () {
    return false;
};

dacfuncs.testListyItem = function (item) {
    return item.content;
};

dacfuncs.testListyGroupKey = function (item) {
    return item.group;
};

dacfuncs.testListyGroupTitle = function (groupKey, items) {
    return `${groupKey} (${items.length})`;
};

dacfuncs.testButtonClassNames = function () {
    return {
        root: "test-button-function-root",
        content: "test-button-function-content",
    };
};

dacfuncs.testButtonStyles = function () {
    return {
        root: {
            borderRadius: 17,
        },
    };
};

dacfuncs.testTreeSwitcher = function (node) {
    return {
        namespace: "dash_html_components",
        type: "Span",
        props: { children: node.expanded ? "-" : "+", className: "test-tree-switcher" }
    };
};
