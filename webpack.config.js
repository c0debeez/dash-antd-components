const fs = require("fs");
const path = require("path");
const TerserPlugin = require("terser-webpack-plugin");
const WebpackDashDynamicImport = require("@plotly/webpack-dash-dynamic-import");

const dashLibraryName = "dash_antd_components";
const visualizationChunks = new Set(["async-chart", "async-chart-ava", "async-infographic", "async-sheet"]);
const canvasChunks = new Set(["async-chart", "async-sheet"]);
const highlightChunks = new Set(["async-highlight", "async-markdown"]);
const mediaChunks = new Set(["async-audio", "async-video"]);

module.exports = (env = {}) => {
    const isDevelopment = env.development === true || env.development === "true";
    const mode = isDevelopment ? "development" : "production";
    const jsxRuntime = path.resolve(__dirname, "src/utils/jsxRuntime.ts");
    const entry = {
        [dashLibraryName]: path.join(__dirname, "src/index.ts"),
    };
    const output = {
        path: path.join(__dirname, dashLibraryName),
        chunkFilename: ({ chunk }) => (chunk?.name?.startsWith("async-") ? "[name].js" : "async-[contenthash:12].js"),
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
    };

    // noinspection WebpackConfigHighlighting
    return {
        output,
        cache: false,
        devtool: isDevelopment ? "source-map" : false,
        mode,
        entry,
        target: "web",
        externals,
        resolve: {
            alias: [
                { name: "react/jsx-runtime", alias: jsxRuntime, onlyModule: true },
                { name: "react/jsx-dev-runtime", alias: jsxRuntime, onlyModule: true },
            ],
            modules: [path.resolve(__dirname, "src"), "node_modules"],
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
            moduleIds: isDevelopment ? "named" : "deterministic",
            concatenateModules: true,
            minimizer: [
                new TerserPlugin({
                    parallel: true,
                    extractComments: false,
                    terserOptions: {
                        compress: {
                            passes: 1,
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
                    sanitizer: {
                        name: "async-sanitizer",
                        test: /[\\/]node_modules[\\/]dompurify[\\/]/,
                        priority: 40,
                        enforce: true,
                    },
                    treeShared: {
                        name: "async-tree-shared",
                        test: /[\\/]node_modules[\\/]@rc-component[\\/]tree[\\/]/,
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    selectShared: {
                        name: "async-select-shared",
                        test: /[\\/]node_modules[\\/](?:antd[\\/]es|@rc-component)[\\/]select[\\/]/,
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    virtualListShared: {
                        name: "async-virtual-list-shared",
                        test: /[\\/]node_modules[\\/]@rc-component[\\/]virtual-list[\\/]/,
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    menuShared: {
                        name: "async-menu-shared",
                        test: /[\\/]node_modules[\\/](?:antd[\\/]es[\\/]menu|@rc-component[\\/](?:menu|overflow))[\\/]/,
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    antvCanvasShared: {
                        name: "async-viz-canvas-shared",
                        test: /[\\/]node_modules[\\/](?:@antv[\\/](?:g|g-[^\\/]+)|gl-matrix)[\\/]/,
                        chunks: (chunk) => canvasChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 45,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    // Only S2 and the optional AVA engine import the entire Lodash build.
                    lodashFull: {
                        name: "async-viz-lodash",
                        test: /[\\/]node_modules[\\/]lodash[\\/]lodash\.js$/,
                        chunks: (chunk) => visualizationChunks.has(chunk.name),
                        priority: 41,
                        enforce: true,
                    },
                    visualizationCommon: {
                        name: "async-viz-shared",
                        chunks: (chunk) => visualizationChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 30,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    // Keep component-specific splits below the shared visualization groups.
                    chartComponents: {
                        name: "async-chart-components",
                        test: /[\\/]node_modules[\\/]@antv[\\/]component[\\/]/,
                        chunks: (chunk) => chunk.name === "async-chart",
                        priority: 25,
                        enforce: true,
                    },
                    infographicDesigns: {
                        name: "async-infographic-designs",
                        test: /[\\/]node_modules[\\/]@antv[\\/]infographic[\\/]esm[\\/]designs[\\/]/,
                        chunks: (chunk) => chunk.name === "async-infographic",
                        priority: 25,
                        enforce: true,
                    },
                    highlightShared: {
                        name: "async-highlight-shared",
                        test: (module) => {
                            const resource = module.resource || "";
                            return (
                                resource.includes(`${path.sep}prism-react-renderer${path.sep}`) ||
                                resource.endsWith(`${path.sep}src${path.sep}utils${path.sep}highlight.tsx`) ||
                                resource.endsWith(
                                    `${path.sep}src${path.sep}components${path.sep}fragments${path.sep}Highlight.css`
                                )
                            );
                        },
                        chunks: (chunk) => highlightChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 40,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                    mediaShared: {
                        name: "async-media-shared",
                        chunks: (chunk) => mediaChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                },
            },
        },
        plugins: [
            new WebpackDashDynamicImport(),
            (compiler) => {
                compiler.hooks.afterEmit.tap("ChunkGroupManifest", (compilation) => {
                    const groups = Object.fromEntries(
                        [...compilation.namedChunkGroups].map(([name, group]) => [
                            name,
                            group.getFiles().filter((file) => file.endsWith(".js")),
                        ])
                    );
                    const dir = path.resolve(__dirname, "build");
                    fs.mkdirSync(dir, { recursive: true });
                    fs.writeFileSync(path.join(dir, "chunk-groups.json"), JSON.stringify(groups, null, 2));
                });
            },
        ],
        module: {
            rules: [
                {
                    // G's ImageExporter is unused: DAC exports from the canvas directly.
                    // Keep html2canvas if a future G version actually calls it.
                    test: /[\\/]node_modules[\\/]html2canvas[\\/]/,
                    issuer: /[\\/]@antv[\\/]g[\\/]/,
                    sideEffects: false,
                },
                {
                    test: /\.tsx?$/,
                    use: "ts-loader",
                    exclude: /node_modules/,
                },
                {
                    test: /\.css$/,
                    sideEffects: true,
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
