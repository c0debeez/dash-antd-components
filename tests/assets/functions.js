var antfuncs = (window.dashAntdFunctions = window.dashAntdFunctions || {});

antfuncs.testFormList = function () {
    return React.createElement("div", { className: "test-form-list-content" }, "FormList");
};

antfuncs.testBeforeUpload = function () {
    return false;
};

antfuncs.testButtonClassNames = function () {
    return {
        root: "test-button-function-root",
        content: "test-button-function-content",
    };
};

antfuncs.testButtonStyles = function () {
    return {
        root: {
            borderRadius: 17,
        },
    };
};
