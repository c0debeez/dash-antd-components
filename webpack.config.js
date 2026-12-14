const path = require("path");
const webpack = require("webpack");
const TerserPlugin = require("terser-webpack-plugin");
const WebpackDashDynamicImport = require("@plotly/webpack-dash-dynamic-import");

const dashLibraryName = "dash_antd_components";
const visualizationChunks = new Set(["async-chart", "async-chart-ava", "async-infographic", "async-sheet"]);
const canvasChunks = new Set(["async-chart", "async-sheet"]);
const highlightChunks = new Set(["async-highlight", "async-markdown", "async-mermaid"]);
const mediaChunks = new Set(["async-audio-player", "async-video-player"]);
const dndChunks = new Set(["async-dnd", "async-sheet"]);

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
                // Use the self-contained ESM build so Mermaid's D3 exports stay out of AntV chunks.
                { name: "mermaid", alias: require.resolve("mermaid/dist/mermaid.esm.min.mjs"), onlyModule: true },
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
            moduleIds: "named",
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
                    antvCanvasShared: {
                        name: "async-viz-canvas-shared",
                        test: /[\\/]node_modules[\\/](?:@antv[\\/](?:g|g-[^\\/]+)|html2canvas|gl-matrix)[\\/]/,
                        chunks: (chunk) => canvasChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 45,
                        reuseExistingChunk: true,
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
                    dndShared: {
                        name: "async-dnd-shared",
                        test: /[\\/]@dnd-kit[\\/]/,
                        chunks: (chunk) => dndChunks.has(chunk.name),
                        minChunks: 2,
                        priority: 35,
                        reuseExistingChunk: true,
                        enforce: true,
                    },
                },
            },
        },
        plugins: [
            new webpack.NormalModuleReplacementPlugin(
                /(?:^|[\\/])core[\\/]i18n[\\/]load-locale\.js$/,
                path.join(__dirname, "src/components/fragments/mediaLocaleLoader.ts")
            ),
            new WebpackDashDynamicImport(),
        ],
        module: {
            rules: [
                {
                    // Keep Mermaid's internal diagram imports in the single lazy Dash resource.
                    test: /[\\/](?:mermaid|@mermaid-js[\\/]parser)[\\/]dist[\\/].*\.mjs$/,
                    parser: { dynamicImportMode: "eager" },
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
