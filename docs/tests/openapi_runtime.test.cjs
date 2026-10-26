const { readFileSync } = require("node:fs");
const { resolve } = require("node:path");
const { runInNewContext } = require("node:vm");
const { test } = require("node:test");
const { spawnSync } = require("node:child_process");
const assert = require("node:assert/strict");

function runtime(fetcher) {
    const updates = [];
    const context = {
        URL,
        URLSearchParams,
        Headers,
        FormData,
        Blob,
        Uint8Array,
        atob,
        AbortController,
        TextDecoder,
        setTimeout,
        clearTimeout,
        performance,
        fetch: fetcher,
        window: {
            location: { href: "https://docs.test/service/api/docs", origin: "https://docs.test" },
            dash_clientside: {
                no_update: "NO_UPDATE",
                callback_context: { triggered: [{ prop_id: "openapi-send.n_clicks" }] },
                set_props: (id, props) => updates.push([id, props]),
            },
        },
        document: { documentElement: {}, getElementById: () => true },
        MutationObserver: class {
            observe() {}
        },
    };
    runInNewContext(readFileSync(resolve(__dirname, "../src/assets/js/openapi.js"), "utf8"), context);
    return { ...context.window.dash_clientside.openapi, context, updates };
}

function prepare(operation, values = [], media = null, body = "", headers = "{}", files = [], names = []) {
    return runtime().prepare(
        operation,
        values,
        media,
        body,
        headers,
        "token",
        files,
        names,
        "/service/api/openapi.json"
    );
}

test("page authorization saves explicitly, cancels drafts, validates headers and clears secrets", () => {
    const api = runtime();
    const trigger = (id) => {
        api.context.window.dash_clientside.callback_context.triggered = [{ prop_id: id }];
    };
    const invoke = (token, headers, saved = {}) => api.authorize(1, 1, 1, 1, 1, token, headers, saved, {});
    trigger("openapi-auth-save.n_clicks");
    const saved = invoke("secret", '{"X-API-Key":"private"}');
    assert.equal(saved.token, "secret");
    assert.equal(saved.headers["X-API-Key"], "private");
    trigger("openapi-auth-close.n_clicks");
    assert.equal(invoke("unsaved", "{}", saved), "NO_UPDATE");
    assert.equal(api.updates.findLast(([id]) => id === "openapi-token")[1].value, "secret");
    trigger("openapi-auth-save.n_clicks");
    assert.equal(invoke("secret", '{"Host":"bad"}', saved), "NO_UPDATE");
    assert.equal(api.updates.findLast(([id]) => id === "openapi-auth-error")[1].children, "browser_header");
    trigger("openapi-auth-clear.n_clicks");
    assert.equal(Object.keys(invoke("secret", "{}", saved)).length, 0);
    assert.equal(api.updates.findLast(([id]) => id === "openapi-token")[1].value, "");
});

test("all debugger operations use the explicitly saved page authorization", async () => {
    const requests = [];
    const api = runtime(async (url, options) => {
        requests.push(options);
        return new Response("ok");
    });
    for (const path of ["/first", "/second"]) {
        await api.executeAuthorized(
            1,
            { path, method: "GET" },
            [],
            null,
            "",
            {
                token: "secret",
                headers: { "X-API-Key": "private" },
            },
            [],
            [],
            "/api/openapi.json",
            {}
        );
    }
    for (const request of requests) {
        assert.equal(request.headers.get("Authorization"), "Bearer secret");
        assert.equal(request.headers.get("X-API-Key"), "private");
    }
    await api.executeAuthorized(
        1,
        { path: "/third", method: "GET" },
        [],
        null,
        "",
        {},
        [],
        [],
        "/api/openapi.json",
        {}
    );
    assert.equal(requests.at(-1).headers.has("Authorization"), false);
    assert.equal(requests.at(-1).headers.has("X-API-Key"), false);
});

test("schema loads automatically and reports errors without a reload control", async () => {
    const api = runtime(async () => new Response(JSON.stringify({ openapi: "3.1.0", paths: {} })));
    const result = await api.load("/api/openapi.json");
    assert.equal(result[0].openapi, "3.1.0");
    assert.equal(result[1], "");
    assert.equal(api.updates.at(-1)[0], "openapi-loading");
    assert.equal(api.updates.at(-1)[1].spinning, false);
    const failed = runtime(async () => {
        throw new Error("schema unavailable");
    });
    const error = await failed.load("/api/openapi.json");
    assert.equal(error[0], null);
    assert.equal(error[1], "network_error");
});

test("path encoding, query escaping, integer/boolean/nullable values and browser credentials", () => {
    const request = prepare(
        {
            path: "/pets/{id}",
            method: "GET",
            parameters: [
                { name: "id", in: "path", required: true },
                { name: "q", in: "query" },
                { name: "n", in: "query", schema: { type: "integer" } },
                { name: "flag", in: "query", schema: { type: ["boolean", "null"] } },
            ],
        },
        ["a/b", "x & y", "2", "false"]
    );
    assert.equal(new URL(request.url).pathname, "/service/pets/a%2Fb");
    assert.equal(new URL(request.url).searchParams.get("q"), "x & y");
    assert.equal(new URL(request.url).searchParams.get("flag"), "false");
    assert.equal(request.options.headers.get("Authorization"), "Bearer token");
    assert.equal(request.options.credentials, "same-origin");
    assert.equal(request.options.redirect, "error");
});

test("arrays, deepObject and matrix parameter serialization", () => {
    const request = prepare(
        {
            path: "/pets/{id}",
            method: "GET",
            parameters: [
                { name: "id", in: "path", style: "matrix", explode: true, schema: { type: "array" } },
                { name: "tags", in: "query", schema: { type: "array" } },
                { name: "filter", in: "query", style: "deepObject", schema: { type: "object" } },
            ],
        },
        ["[1,2]", '["a","b"]', '{"name":"A&B"}']
    );
    const url = new URL(request.url);
    assert.equal(url.pathname, "/service/pets/;id=1;id=2");
    assert.deepEqual(url.searchParams.getAll("tags"), ["a", "b"]);
    assert.equal(url.searchParams.get("filter[name]"), "A&B");
});

test("invalid inputs, external targets and browser-owned headers are rejected", () => {
    const operation = {
        path: "/pets/{id}",
        method: "GET",
        parameters: [{ name: "id", in: "path", required: true, schema: { type: "integer" } }],
    };
    assert.throws(() => prepare(operation, [""]), /required_parameter/);
    assert.throws(() => prepare(operation, ["1.5"]), /expected_integer/);
    assert.throws(() => prepare({ path: "//external.test/api", method: "GET" }), /invalid_path/);
    assert.throws(() => prepare({ path: "/../../admin", method: "GET" }), /invalid_url/);
    assert.throws(
        () => prepare({ path: "/pets", method: "GET" }, [], null, "", '{"Cookie":"secret"}'),
        /browser_header/
    );
    assert.throws(() => prepare({ path: "/pets", method: "TRACE" }), /unsupported_method/);
});

test("header objects use simple/explode serialization", () => {
    const request = prepare(
        {
            path: "/pets",
            method: "GET",
            parameters: [{ name: "x-filter", in: "header", explode: true, schema: { type: "object" } }],
        },
        ['{"active":false,"n":0}']
    );
    assert.equal(request.options.headers.get("x-filter"), "active=false,n=0");
});

test("JSON and URL-encoded request bodies retain typed values", () => {
    const operation = { path: "/pets", method: "POST", requestBody: { required: true } };
    const json = prepare(operation, [], "application/json", '{"active":false,"n":0}');
    assert.equal(json.options.body, '{"active":false,"n":0}');
    const form = prepare(operation, [], "application/x-www-form-urlencoded", '{"tags":["a","b"],"n":0}');
    assert.deepEqual(form.options.body.getAll("tags"), ["a", "b"]);
    assert.equal(form.options.body.get("n"), "0");
    assert.throws(() => prepare(operation, [], "application/json", "invalid"), /invalid_json/);
});

test("multipart upload uses the declared binary field and lets fetch assign its boundary", async () => {
    const operation = {
        path: "/upload",
        method: "POST",
        requestBody: {
            content: {
                "multipart/form-data": {
                    schema: { properties: { attachment: { type: "string", format: "binary" } } },
                },
            },
        },
    };
    const request = prepare(
        operation,
        [],
        "multipart/form-data",
        '{"attachment":"","name":"test"}',
        "{}",
        ["data:text/plain;base64,aGVsbG8="],
        ["hello.txt"]
    );
    assert.equal(request.options.headers.has("Content-Type"), false);
    assert.equal(await request.options.body.get("attachment").text(), "hello");
    assert.equal(request.options.body.get("attachment").name, "hello.txt");
});

test("HTTP errors remain inspectable instead of becoming transport exceptions", async () => {
    const api = runtime(
        async () =>
            new Response('{"detail":"invalid"}', { status: 422, headers: { "content-type": "application/json" } })
    );
    const result = await api.execute(
        1,
        { path: "/pets", method: "GET" },
        [],
        null,
        "",
        "{}",
        "",
        [],
        [],
        "/service/api/openapi.json"
    );
    assert.match(result[0], /422/);
    assert.match(result[1], /"detail": "invalid"/);
    assert.equal(result[4], false);
    URL.revokeObjectURL(result[3]);
});

test("large streaming previews are bounded and never offered as complete downloads", async () => {
    const api = runtime(
        async () => new Response("x".repeat(3 * 1024 * 1024), { headers: { "content-type": "text/plain" } })
    );
    const result = await api.execute(
        1,
        { path: "/stream", method: "GET" },
        [],
        null,
        "",
        "{}",
        "",
        [],
        [],
        "/service/api/openapi.json"
    );
    assert.equal(result[1].length, 2 * 1024 * 1024);
    assert.match(result[0], /limited/);
    assert.equal(result[4], true);
});

test("request examples share serialization and produce valid escaped Shell, JavaScript and Python", () => {
    const api = runtime();
    const operation = {
        path: "/pets/{id}",
        method: "POST",
        parameters: [{ name: "id", in: "path", required: true }],
        requestBody: { content: { "application/json": { schema: { type: "object" } } } },
    };
    const template = {
        parameters: ["O'Reilly & friends"],
        media: "application/json",
        body: JSON.stringify({ active: false, n: 0, text: "a'b\\c" }),
    };
    for (const language of ["shell", "javascript", "python"]) {
        const [code, grammar] = api.examples(operation, template, language, "/service/api/openapi.json");
        assert.match(code, /Reilly%20%26%20friends/);
        assert.equal(grammar, language === "shell" ? "bash" : language);
        if (language === "shell") assert.equal(spawnSync("bash", ["-n"], { input: code }).status, 0);
        if (language === "javascript") assert.doesNotThrow(() => new Function(`return async function(){${code}}`));
        if (language === "python")
            assert.equal(
                spawnSync("python3", ["-c", "import ast,sys;ast.parse(sys.stdin.read())"], { input: code }).status,
                0
            );
    }
});

test("multipart examples assign their own boundary and include Pydantic binary fields", () => {
    const api = runtime();
    const operation = {
        path: "/upload",
        method: "POST",
        parameters: [],
        requestBody: {
            content: {
                "multipart/form-data": {
                    schema: {
                        properties: {
                            file: {
                                type: "array",
                                items: { type: "string", contentMediaType: "application/octet-stream" },
                            },
                        },
                    },
                },
            },
        },
    };
    const template = { parameters: [], media: "multipart/form-data", body: '{"file":[""],"name":"example"}' };
    const [shell] = api.examples(operation, template, "shell", "/service/api/openapi.json");
    const [python] = api.examples(operation, template, "python", "/service/api/openapi.json");
    const [javascript] = api.examples(operation, template, "javascript", "/service/api/openapi.json");
    assert.match(shell, /file=@\.\/example.txt/);
    assert.doesNotMatch(shell, /content-type/i);
    assert.match(python, /files=\[/);
    assert.match(javascript, /new FormData/);
    assert.equal(
        spawnSync("python3", ["-c", "import ast,sys;ast.parse(sys.stdin.read())"], { input: python }).status,
        0
    );
});

test("requests samples execute with typed JSON, UTF-8 raw bodies and incremental SSE", () => {
    const api = runtime();
    for (const media of ["application/json", "text/plain"]) {
        const payload = { prompt: "中文 O'Reilly\\path", active: false, count: 0, missing: null };
        const text = media.includes("json") ? JSON.stringify(payload) : "中文 raw\nbody";
        const operation = {
            path: "/generate",
            method: "POST",
            parameters: [],
            responses: { 200: { content: { "text/event-stream": {} } } },
        };
        const template = { parameters: [], media, body: text };
        const [python] = api.examples(operation, template, "python", "/api/openapi.json");
        const [shell] = api.examples(operation, template, "shell", "/api/openapi.json");
        assert.match(shell, /curl --no-buffer --request POST/);
        assert.match(shell, /accept: text\/event-stream/);
        assert.match(python, /import requests/);
        assert.doesNotMatch(python, /httpx|content=/);
        const harness = `import sys, types, json
class Response:
    status_code = 200
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def iter_lines(self, **kwargs):
        assert kwargs == {"chunk_size": 1, "decode_unicode": True}
        return iter(["data: ready", ""])
def request(*args, **kwargs):
    assert kwargs["timeout"] == (10, 60)
    assert kwargs["stream"] is True
    assert kwargs["allow_redirects"] is False
    print("CAPTURE:" + json.dumps(kwargs, default=lambda value: value.decode("utf-8")))
    return Response()
sys.modules["requests"] = types.SimpleNamespace(request=request)
exec(sys.stdin.read())
`;
        const result = spawnSync("python3", ["-c", harness], { input: python, encoding: "utf8" });
        assert.equal(result.status, 0, result.stderr);
        const captured = JSON.parse(
            result.stdout
                .split("\n")
                .find((line) => line.startsWith("CAPTURE:"))
                .slice(8)
        );
        assert.equal(captured.headers.accept, "text/event-stream");
        if (media.includes("json")) assert.deepEqual(captured.json, payload);
        else assert.equal(captured.data, text);
    }
});

test("field editors preserve false and zero and prevent invalid JSON submission", () => {
    const api = runtime();
    const template = {
        key: "POST /pets",
        body: "{}",
        fields: [
            { name: "enabled", schema: { type: "boolean" } },
            { name: "count", schema: { type: "integer" } },
            { name: "tags", schema: { type: "array" } },
        ],
    };
    const body = api.syncBody(template, "fields", [false, 0, '["a"]'], "{}");
    assert.equal(body, '{\n  "enabled": false,\n  "count": 0,\n  "tags": [\n    "a"\n  ]\n}');
    assert.equal(api.syncBody(template, "fields", [false, 0, "bad"], "{}"), "NO_UPDATE");
    assert.ok(api.updates.some(([id, props]) => id === "openapi-send" && props.disabled === true));
});

test("localized errors use catalog labels rather than raw exceptions or credential contents", async () => {
    const api = runtime(async () => {
        throw new Error("raw secret error");
    });
    const result = await api.load("/api/openapi.json", { network_error: "网络请求失败" });
    assert.equal(result[1], "网络请求失败");
    assert.doesNotMatch(result[1], /secret/);
});
