var antfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

antfuncs.testFormList = function () {
    return React.createElement("div", { className: "test-form-list-content" }, "FormList");
};

antfuncs.testBeforeUpload = function () {
    return false;
};
