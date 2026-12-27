// eslint.config.js
import tsParser from "@typescript-eslint/parser";
import tsPlugin from "@typescript-eslint/eslint-plugin";
import reactPlugin from "eslint-plugin-react";
import reactHooksPlugin from "eslint-plugin-react-hooks";
import prettierConfig from "eslint-config-prettier";

export default [
    {
        ignores: ["webpack/*"],
    },
    {
        files: ["**/*.{js,jsx,ts,tsx}", "!node_modules/**"],
        languageOptions: {
            parser: tsParser,
            parserOptions: { ecmaVersion: "latest", sourceType: "module" },
        },
        plugins: {
            "@typescript-eslint": tsPlugin,
            react: reactPlugin,
            "react-hooks": reactHooksPlugin,
        },
        rules: {
            ...reactPlugin.configs.recommended.rules,
            ...tsPlugin.configs.recommended.rules,
            // Keep the two runtime checks independent of React Compiler diagnostics.
            "react-hooks/rules-of-hooks": "error",
            "react-hooks/exhaustive-deps": "warn",
            ...(process.env.DAC_COMPILER_AUDIT === "1" ? reactHooksPlugin.configs.recommended.rules : {}),
            ...prettierConfig.rules,
        },
        settings: { react: { version: "detect" } },
    },
    {
        files: ["webpack.config.js"],
        rules: { "@typescript-eslint/no-require-imports": "off" },
    }
];
