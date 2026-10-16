const fs = require("node:fs");
const path = require("node:path");

const bundle = fs.readFileSync(path.resolve(__dirname, "../../src/assets/js/bundle.js"), "utf8");

module.exports = (name) => {
    const start = bundle.indexOf(`// ${name}\n`);
    if (start < 0) throw new Error(`Missing ${name} in bundle.js`);
    const body = bundle.slice(start + name.length + 4);
    const end = body.indexOf("\n})();");
    if (end < 0) throw new Error(`Unterminated ${name} in bundle.js`);
    return body.slice(0, end + "\n})();".length);
};
