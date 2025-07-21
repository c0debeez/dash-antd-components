// eslint.config.js
module.exports = [
    {
        ignores: ["webpack/*"]
    }, {
        files: ["**/*.{js,jsx,ts,tsx}", "!node_modules/**"],
        languageOptions: {
            parser: require("@typescript-eslint/parser"),
            parserOptions: { ecmaVersion: "latest", sourceType: "module" }
        },
        plugins: {
            "@typescript-eslint": require("@typescript-eslint/eslint-plugin"),
            "react": require("eslint-plugin-react"),
            "react-hooks": require("eslint-plugin-react-hooks"),
            "jest": require("eslint-plugin-jest")
        },
        rules: {
            ...require("eslint-plugin-react").configs.recommended.rules,
            ...require("@typescript-eslint/eslint-plugin").configs.recommended.rules,
            ...require("eslint-plugin-react-hooks").configs.recommended.rules,
            ...require("eslint-config-prettier").rules
        },
        settings: {
            react: { version: "detect" }
        }
    }];