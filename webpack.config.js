import path from "path";
import { createRequire } from "module";
import { fileURLToPath } from "url";
import TerserPlugin from "terser-webpack-plugin";
import WebpackDashDynamicImport from "@plotly/webpack-dash-dynamic-import";

const require = createRequire(import.meta.url);
const packagejson = require("./package.json");

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const dashLibraryName = packagejson.name.replace(/-/g, "_");

export default function (env, argv) {
    const mode = (argv && argv.mode) || "production";
    const entry = [path.join(__dirname, "src/index.ts")];
    const output = {
        path: path.join(__dirname, dashLibraryName),
        chunkFilename: "[name].js",
        filename: `${dashLibraryName}.js`,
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
    };

    return {
        output,
        mode,
        entry,
        target: "web",
        externals,
        resolve: {
            modules: [
                path.resolve(__dirname, 'src'),
                'node_modules'
            ],
            extensions: [".ts", ".tsx", ".js", ".jsx", ".json"],
        },
        performance: {
            hints: false,
            maxEntrypointSize: 512000,
            maxAssetSize: 512000,
        },
        optimization: {
            minimize: true,
            chunkIds: "total-size",
            moduleIds: "size",
            minimizer: [new TerserPlugin({ terserOptions: { format: { comments: false } }, extractComments: false })],
            usedExports: true,
            splitChunks: {
                name: "[name].js",
                cacheGroups: {
                    async: {
                        chunks: "async",
                        minSize: 0,
                        name(module, chunks, cacheGroupKey) {
                            return `${cacheGroupKey}-${chunks[0].name}`;
                        },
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
            ],
        },
    };
}
