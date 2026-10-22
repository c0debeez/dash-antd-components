const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const ts = require("typescript");

const ConfigContext = React.createContext({});
const source = ts.transpileModule(fs.readFileSync("src/components/fragments/mediaLocale.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, esModuleInterop: true },
}).outputText;
const context = {
    exports: {},
    require: (name) => {
        if (name === "antd/es/config-provider") return { ConfigContext };
        if (name === "utils/locales")
            return {
                DEFAULT_ANTD_LOCALE: { locale: "zh-cn" },
                normalizeAntdLocaleName: (value) => {
                    const supported = new Set(["zh-cn", "zh-tw", "en", "en-us", "fr-fr"]);
                    return supported.has(value.toLowerCase().replace("_", "-")) ? value : undefined;
                },
            };
        if (name === "@videojs/react/i18n/locales/zh-CN/register") return {};
        return require(name);
    },
};
vm.runInNewContext(source, context);

const Probe = ({ lang }) => React.createElement("span", null, context.exports.useMediaLocale(lang));
const render = (providerLocale, lang) =>
    renderToStaticMarkup(
        React.createElement(
            ConfigContext.Provider,
            { value: { locale: providerLocale ? { locale: providerLocale } : undefined } },
            React.createElement(Probe, { lang })
        )
    );

assert.equal(render(undefined), "<span>zh-cn</span>");
assert.equal(render("en", undefined), "<span>en</span>");
assert.equal(render("fr-fr", undefined), "<span>fr-fr</span>");
assert.equal(render("en", "zh_TW"), "<span>zh-TW</span>");
assert.equal(render("en", "  "), "<span>en</span>");
assert.equal(render("en", "oc"), "<span>en</span>");
assert.equal(render("te", undefined), "<span>zh-cn</span>");
