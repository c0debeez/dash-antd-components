const fs = require("fs/promises");
const path = require("path");
const TerserPlugin = require("terser-webpack-plugin");
const WebpackDashDynamicImport = require("@plotly/webpack-dash-dynamic-import");

const dashLibraryName = "dash_antd_components";
const antDesignIconModules = path.join(path.dirname(require.resolve("@ant-design/icons/package.json")), "es/icons");

class GeneratedPropTypesPlugin {
    apply(compiler) {
        compiler.hooks.thisCompilation.tap("GeneratedPropTypesPlugin", (compilation) => {
            compilation.hooks.processAssets.tapPromise(
                {
                    name: "GeneratedPropTypesPlugin",
                    stage: compiler.webpack.Compilation.PROCESS_ASSETS_STAGE_ADDITIONS,
                },
                async () => {
                    const filename = "proptypes.js";
                    const target = path.join(compiler.options.output.path, filename);
                    let source;

                    try {
                        source = await fs.readFile(target, "utf8");
                    } catch (error) {
                        if (error.code === "ENOENT") {
                            return;
                        }
                        throw error;
                    }

                    // dash-generate-components currently emits wildcard prop names without quotes.
                    const normalized = source.replace(/\b(data-\*|aria-\*):/g, '"$1":');
                    compilation.emitAsset(filename, new compiler.webpack.sources.RawSource(normalized));
                }
            );
        });
    }
}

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
                    asyncShared: {
                        name: "async-shared",
                        chunks: (chunk) => ["async-data-entry", "async-data-display"].includes(chunk.name),
                        minChunks: 2,
                        minSize: 10000,
                        priority: 20,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                },
            },
        },
        plugins: [new WebpackDashDynamicImport(), ...(!isDevelopment ? [new GeneratedPropTypesPlugin()] : [])],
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
            ],
        },
    };
};
