var dacfuncs = (window.dashAntdFunctions = window.dashAntdFunctions || {});

dacfuncs.testFormList = function () {
    return React.createElement("div", { className: "test-form-list-content" }, "FormList");
};

dacfuncs.testBeforeUpload = function () {
    return false;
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
