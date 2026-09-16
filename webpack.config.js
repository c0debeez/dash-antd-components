const fs = require("fs/promises");
const path = require("path");
const TerserPlugin = require("terser-webpack-plugin");
const WebpackDashDynamicImport = require("@plotly/webpack-dash-dynamic-import");

const dashLibraryName = "dash_antd_components";
const antDesignIconModules = path.join(path.dirname(require.resolve("@ant-design/icons/package.json")), "es/icons");
const leafletPackagePath = path.dirname(require.resolve("leaflet/package.json"));
const antvVisualizationChunks = new Set(["async-g2", "async-g6", "async-s2", "async-s2-export", "async-s2-switcher"]);
const s2Chunks = new Set(["async-s2", "async-s2-export", "async-s2-switcher"]);

class CleanAsyncChunksPlugin {
    apply(compiler) {
        const clean = async () => {
            const outputPath = compiler.options.output.path;
            let entries;

            try {
                entries = await fs.readdir(outputPath, { withFileTypes: true });
            } catch (error) {
                if (error.code === "ENOENT") {
                    return;
                }
                throw error;
            }

            await Promise.all(
                entries
                    .filter(
                        (entry) =>
                            entry.isFile() &&
                            (/^async-[a-z0-9-]+\.js(?:\.map)?$/.test(entry.name) ||
                                /^[a-f0-9]{20}\.png$/.test(entry.name))
                    )
                    .map((entry) => fs.unlink(path.join(outputPath, entry.name)))
            );
        };

        compiler.hooks.beforeRun.tapPromise("CleanAsyncChunksPlugin", clean);
        compiler.hooks.watchRun.tapPromise("CleanAsyncChunksPlugin", clean);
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
                    antvShared: {
                        name: "async-antv-shared",
                        test: /[\\/]node_modules[\\/](?:@antv[\\/](?:component|coord|g|g-canvas|g-lite|g-math)|gl-matrix|html2canvas)[\\/]/,
                        chunks: (chunk) => antvVisualizationChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 30,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    s2Core: {
                        name: "async-s2-core",
                        chunks: (chunk) => s2Chunks.has(chunk.name),
                        minChunks: 2,
                        priority: 20,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                },
            },
        },
        plugins: [new CleanAsyncChunksPlugin(), new WebpackDashDynamicImport()],
        module: {
            rules: [
                {
                    // Keep React-version adapters inside the registered lazy G6 chunk.
                    test: /[\\/]@antv[\\/]g6-extension-react[\\/]esm[\\/]react-node[\\/]render\.js$/,
                    parser: { dynamicImportMode: "eager" },
                },
                {
                    // Leaflet's small marker and layer-control images belong to its lazy chunk.
                    test: /\.(?:gif|jpe?g|png|webp)$/i,
                    include: leafletPackagePath,
                    type: "asset/inline",
                },
                {
                    // X6 declares ESM but ships extensionless relative imports.
                    test: /[\\/]@antv[\\/]x6[\\/]es[\\/].*\.js$/,
                    resolve: { fullySpecified: false },
                },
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
