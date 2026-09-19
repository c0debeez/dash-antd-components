const path = require("path");
const TerserPlugin = require("terser-webpack-plugin");
const WebpackDashDynamicImport = require("@plotly/webpack-dash-dynamic-import");

const dashLibraryName = "dash_antd_components";
const antDesignIconModules = path.join(path.dirname(require.resolve("@ant-design/icons/package.json")), "es/icons");
const visualizationChunks = new Set([
    "async-chart",
    "async-infographic",
    "async-sheet",
    "async-sheet-export",
    "async-sheet-switcher",
]);
const sheetChunks = new Set(["async-sheet", "async-sheet-export", "async-sheet-switcher"]);
const prismChunks = new Set(["async-markdown", "async-prism"]);

// Dash versions before React 19 do not provide ReactJSXRuntime. The fallback
// keeps the automatic JSX transform external without breaking those runtimes.
const jsxRuntimeExternal = `var (window.ReactJSXRuntime || (window.ReactJSXRuntime = (function (React) {
function jsx(type, config, maybeKey) {
var props = {};
var children = null;
if (config != null) {
if (config.key !== undefined) {
props.key = '' + config.key;
}
for (var propName in config) {
if (
Object.prototype.hasOwnProperty.call(config, propName) &&
propName !== 'key' &&
propName !== '__self' &&
propName !== '__source'
) {
if (propName === 'children') {
children = config[propName];
} else {
props[propName] = config[propName];
}
}
}
}
if (maybeKey !== undefined) {
props.key = '' + maybeKey;
}
if (children === null || children === undefined) {
return React.createElement(type, props);
}
return Array.isArray(children)
? React.createElement.apply(React, [type, props].concat(children))
: React.createElement(type, props, children);
}
return {jsx: jsx, jsxs: jsx, jsxDEV: jsx, Fragment: React.Fragment};
})(window.React)))`;

module.exports = (env = {}) => {
    const isDevelopment = env.development === true || env.development === "true";
    const mode = isDevelopment ? "development" : "production";
    const entry = {
        [dashLibraryName]: path.join(__dirname, "src/index.ts"),
    };
    const output = {
        path: path.join(__dirname, dashLibraryName),
        chunkFilename: "[name].js",
        filename: "[name].js",
        library: dashLibraryName,
        libraryTarget: "umd",
    };

    const externals = {
        react: {
            commonjs: "react",
            commonjs2: "react",
            amd: "react",
            umd: "react",
            root: "React",
        },
        "react-dom": {
            commonjs: "react-dom",
            commonjs2: "react-dom",
            amd: "react-dom",
            umd: "react-dom",
            root: "ReactDOM",
        },
        "react-dom/client": {
            commonjs: "react-dom/client",
            commonjs2: "react-dom/client",
            amd: "react-dom/client",
            umd: "react-dom/client",
            root: "ReactDOM",
        },
        "react/jsx-runtime": jsxRuntimeExternal,
        "react/jsx-dev-runtime": jsxRuntimeExternal,
    };

    return {
        output,
        devtool: isDevelopment ? "source-map" : false,
        mode,
        entry,
        target: "web",
        externals,
        resolve: {
            modules: [path.resolve(__dirname, "src"), "node_modules"],
            alias: {
                "dac-icon-modules": antDesignIconModules,
            },
            extensions: [".ts", ".tsx", ".js", ".jsx", ".json"],
        },
        performance: {
            hints: false,
            maxEntrypointSize: 512000,
            maxAssetSize: 512000,
        },
        optimization: {
            minimize: true,
            chunkIds: "named",
            moduleIds: "named",
            concatenateModules: true,
            minimizer: [
                new TerserPlugin({
                    parallel: true,
                    extractComments: false,
                    terserOptions: {
                        compress: {
                            passes: 2,
                            pure_getters: true,
                        },
                        format: { comments: false },
                    },
                }),
            ],
            usedExports: true,
            splitChunks: {
                chunks: "async",
                cacheGroups: {
                    default: false,
                    defaultVendors: false,
                    visualizationCommon: {
                        name: "async-visualization-common",
                        chunks: (chunk) => visualizationChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 30,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    sheetCore: {
                        name: "async-sheet-core",
                        chunks: (chunk) => sheetChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 20,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    prismShared: {
                        name: "async-prism-shared",
                        test: (module) => {
                            const resource = module.resource || "";
                            return (
                                resource.includes(`${path.sep}prismjs${path.sep}`) ||
                                resource.endsWith(`${path.sep}src${path.sep}utils${path.sep}prism.ts`) ||
                                resource.endsWith(
                                    `${path.sep}src${path.sep}components${path.sep}fragments${path.sep}Prism.css`
                                )
                            );
                        },
                        chunks: (chunk) => prismChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 40,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                },
            },
        },
        plugins: [new WebpackDashDynamicImport()],
        module: {
            rules: [
                {
                    test: /\.tsx?$/,
                    use: "ts-loader",
                    exclude: /node_modules/,
                },
                {
                    test: /\.css$/,
                    use: [
                        {
                            loader: "style-loader",
                            options: {
                                insert: function insertAtTop(element) {
                                    const parent = document.querySelector("head");
                                    const lastInsertedElement = window._lastElementInsertedByStyleLoader;
                                    if (!lastInsertedElement) {
                                        parent.insertBefore(element, parent.firstChild);
                                    } else if (lastInsertedElement.nextSibling) {
                                        parent.insertBefore(element, lastInsertedElement.nextSibling);
                                    } else {
                                        parent.appendChild(element);
                                    }
                                    window._lastElementInsertedByStyleLoader = element;
                                },
                            },
                        },
                        { loader: "css-loader" },
                    ],
                },
                {
                    // The published ESM components retain Less side-effect imports;
                    // their compiled styles are loaded from the package CSS bundle.
                    test: /[\\/]@antv[\\/]s2-react-components[\\/]esm[\\/].*\.less$/,
                    type: "asset/source",
                },
            ],
        },
    };
};
