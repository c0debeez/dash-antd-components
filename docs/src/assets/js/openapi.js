(function () {
    "use strict";
    window.dash_clientside = window.dash_clientside || {};
    const api = (window.dash_clientside.openapi = {});
    const limit = 2 * 1024 * 1024;
    let controller = null;
    let generation = 0;
    let download = null;
    let loadGeneration = 0;
    let schemaController = null;
    let labels = {};
    let mediaQuery = null;
    let exampleView = "request";
    let resizeObserver = null;
    let observedExplorer = null;

    function compact() {
        const width = document.getElementById("openapi-explorer")?.clientWidth;
        return width ? width <= 760 : Boolean(mediaQuery?.matches);
    }

    function responsive() {
        if (!document.getElementById("openapi-explorer")) return;
        window.dash_clientside.set_props("openapi-directory-details", { open: !compact() });
        window.dash_clientside.set_props("openapi-request-panel", {
            hidden: compact() && exampleView !== "request",
        });
        window.dash_clientside.set_props("openapi-response-panel", {
            hidden: compact() && exampleView !== "response",
        });
    }

    api.exampleView = function (value) {
        exampleView = value || "request";
        if (document.getElementById("openapi-explorer")) {
            window.dash_clientside.set_props("openapi-request-panel", {
                hidden: compact() && exampleView !== "request",
            });
            window.dash_clientside.set_props("openapi-response-panel", {
                hidden: compact() && exampleView !== "response",
            });
        }
        return "";
    };

    function message(key, parameters = {}) {
        return String(labels[key] || key).replace(/\{(\w+)\}/g, (_, name) => String(parameters[name] ?? `{${name}}`));
    }

    function fail(key, parameters) {
        const error = new Error(message(key, parameters));
        error.code = key;
        throw error;
    }

    function parseJSON(value) {
        if (typeof value !== "string") return value;
        try {
            return JSON.parse(value);
        } catch (_) {
            return fail("invalid_json");
        }
    }

    api.authorize = function (open, save, clear, close, cancel, token, headers, saved, ui) {
        labels = ui || labels;
        const trigger = window.dash_clientside.callback_context.triggered?.[0]?.prop_id;
        const set = window.dash_clientside.set_props;
        const unchanged = window.dash_clientside.no_update;
        saved = saved || {};
        set("openapi-auth-error", { children: "" });
        if (trigger === "openapi-authorize.n_clicks") {
            set("openapi-token", { value: saved.token || "" });
            set("openapi-headers", { value: JSON.stringify(saved.headers || {}, null, 2) });
            set("openapi-authorization", { open: true });
            return unchanged;
        }
        if (trigger === "openapi-auth-save.n_clicks") {
            try {
                // Validate browser-owned/invalid header names and values before saving.
                const source = new URL("api/openapi.json", window.location.origin + "/").href;
                api.prepare({ path: "/", method: "GET" }, [], null, "", headers, token, [], [], source);
                saved = { token: (token || "").trim(), headers: parseJSON(headers || "{}") };
            } catch (error) {
                set("openapi-auth-error", { children: error.code ? error.message : message("invalid_headers") });
                return unchanged;
            }
        } else if (trigger === "openapi-auth-clear.n_clicks") {
            saved = {};
        } else {
            set("openapi-authorization", { open: false });
            set("openapi-token", { value: saved.token || "" });
            set("openapi-headers", { value: JSON.stringify(saved.headers || {}, null, 2) });
            return unchanged;
        }
        set("openapi-authorization", { open: false });
        set("openapi-token", { value: saved.token || "" });
        set("openapi-headers", { value: JSON.stringify(saved.headers || {}, null, 2) });
        const active = Boolean(saved.token || Object.keys(saved.headers || {}).length);
        set("openapi-authorize", {
            children: message(active ? "authorized" : "authorize"),
            icon: {
                namespace: "dash_antd_components",
                type: "Icon",
                props: { icon: active ? "lock-outlined" : "unlock-outlined" },
            },
        });
        return saved;
    };

    function reset() {
        generation += 1;
        if (controller) controller.abort();
        controller = null;
        if (download) URL.revokeObjectURL(download);
        download = null;
    }

    function busy(value, disabled = false) {
        if (!document.getElementById("openapi-explorer")) return;
        window.dash_clientside.set_props("openapi-send", { loading: value, disabled });
    }

    function typed(value, schema) {
        schema = schema || {};
        if (schema.anyOf || schema.oneOf)
            schema = (schema.anyOf || schema.oneOf).find((item) => item.type !== "null") || {};
        if (Array.isArray(schema.type)) schema = { ...schema, type: schema.type.find((item) => item !== "null") };
        if (["array", "object", "number", "integer", "boolean"].includes(schema.type)) {
            const parsed = parseJSON(value);
            if (schema.type === "array" && !Array.isArray(parsed)) fail("expected_array");
            if (schema.type === "object" && (parsed === null || typeof parsed !== "object" || Array.isArray(parsed))) {
                fail("expected_object");
            }
            if (["number", "integer"].includes(schema.type) && typeof parsed !== "number") fail("expected_number");
            if (schema.type === "integer" && !Number.isInteger(parsed)) fail("expected_integer");
            if (schema.type === "boolean" && typeof parsed !== "boolean") fail("expected_boolean");
            return parsed;
        }
        return String(value);
    }

    function scalar(value) {
        return typeof value === "object" ? JSON.stringify(value) : String(value);
    }
    function tokens(value) {
        return Array.isArray(value)
            ? value.map(scalar)
            : value && typeof value === "object"
              ? Object.entries(value).flatMap(([key, item]) => [key, scalar(item)])
              : [scalar(value)];
    }

    function pathParameter(parameter, value) {
        const style = parameter.style || "simple";
        const object = value && typeof value === "object" && !Array.isArray(value);
        const pieces =
            object && parameter.explode
                ? Object.entries(value).map(
                      ([key, item]) => `${encodeURIComponent(key)}=${encodeURIComponent(scalar(item))}`
                  )
                : tokens(value).map(encodeURIComponent);
        if (style === "simple") return pieces.join(",");
        if (style === "label") return "." + pieces.join(parameter.explode ? "." : ",");
        if (style === "matrix") {
            if (object && parameter.explode) return ";" + pieces.join(";");
            const name = encodeURIComponent(parameter.name);
            if (Array.isArray(value) && parameter.explode) return pieces.map((item) => `;${name}=${item}`).join("");
            return `;${name}=${pieces.join(",")}`;
        }
        fail("unsupported_style", { style });
    }

    function queryParameter(query, parameter, value) {
        const style = parameter.style || "form";
        const explode = parameter.explode === undefined ? style === "form" : parameter.explode;
        const object = value && typeof value === "object" && !Array.isArray(value);
        if (style === "deepObject" && object) {
            Object.entries(value).forEach(([key, item]) => query.append(`${parameter.name}[${key}]`, scalar(item)));
        } else if (style === "form" && explode && object) {
            Object.entries(value).forEach(([key, item]) => query.append(key, scalar(item)));
        } else if (style === "form" && explode && Array.isArray(value)) {
            value.forEach((item) => query.append(parameter.name, scalar(item)));
        } else if (["form", "spaceDelimited", "pipeDelimited"].includes(style)) {
            const separator = style === "spaceDelimited" ? " " : style === "pipeDelimited" ? "|" : ",";
            query.append(parameter.name, tokens(value).join(separator));
        } else fail("unsupported_style", { style });
    }

    api.prepare = function (operation, values, media, body, extraHeaders, token, files, names, schemaUrl) {
        const source = new URL(schemaUrl, window.location.href);
        const suffix = "/api/openapi.json";
        if (source.origin !== window.location.origin || !source.pathname.endsWith(suffix)) fail("invalid_schema_url");
        const prefix = source.pathname.slice(0, -suffix.length);
        let path = operation.path;
        if (!path.startsWith("/") || path.startsWith("//") || /[?#\\\u0000-\u001f]/.test(path)) fail("invalid_path");
        const headers = new Headers();
        const query = new URLSearchParams();
        const extra = parseJSON(extraHeaders || "{}");
        if (!extra || typeof extra !== "object" || Array.isArray(extra)) fail("headers_object");
        Object.entries(extra).forEach(([key, value]) => {
            if (
                /^(cookie|host|origin|referer|connection|content-length|set-cookie)$|^(sec-|proxy-|access-control-request-)/i.test(
                    key
                )
            ) {
                fail("browser_header", { name: key });
            }
            headers.set(key, String(value));
        });
        if (token) headers.set("Authorization", `Bearer ${token}`);
        (operation.parameters || []).forEach((parameter, index) => {
            if (parameter.in === "cookie") return; // Browser-managed, same-origin cookies only.
            const raw = values[index];
            if (raw === "" || raw === null || raw === undefined) {
                if (parameter.required) fail("required_parameter", { name: parameter.name });
                return;
            }
            const value = typed(raw, parameter.schema);
            if (parameter.in === "path") path = path.split(`{${parameter.name}}`).join(pathParameter(parameter, value));
            else if (parameter.in === "query") queryParameter(query, parameter, value);
            else if (parameter.in === "header") {
                if (parameter.style && parameter.style !== "simple")
                    fail("unsupported_style", { style: parameter.style });
                const object = value && typeof value === "object" && !Array.isArray(value);
                const parts =
                    object && parameter.explode
                        ? Object.entries(value).map(([key, item]) => `${key}=${scalar(item)}`)
                        : tokens(value);
                headers.set(parameter.name, parts.join(","));
            } else fail("unsupported_location", { location: parameter.in });
        });
        if (/[{}]/.test(path)) fail("missing_path");
        const url = new URL(prefix + path, window.location.origin);
        if (url.origin !== source.origin || (prefix && !url.pathname.startsWith(prefix + "/"))) fail("invalid_url");
        url.search = query.toString();
        const options = { method: operation.method, headers, credentials: "same-origin", redirect: "error" };
        if (["TRACE", "CONNECT", "TRACK"].includes(operation.method))
            fail("unsupported_method", { method: operation.method });
        if (media && !["GET", "HEAD"].includes(operation.method)) {
            if (!body && operation.requestBody?.required) fail("required_body");
            if (body) {
                headers.set("Content-Type", media);
                if (media.includes("json")) options.body = JSON.stringify(parseJSON(body));
                else if (media === "application/x-www-form-urlencoded" || media === "multipart/form-data") {
                    const data = parseJSON(body);
                    if (!data || typeof data !== "object" || Array.isArray(data)) fail("form_object");
                    const form = media === "multipart/form-data" ? new FormData() : new URLSearchParams();
                    Object.entries(data).forEach(([key, value]) => {
                        (Array.isArray(value) ? value : [value]).forEach((item) => form.append(key, scalar(item)));
                    });
                    if (media === "multipart/form-data") {
                        headers.delete("Content-Type");
                        const properties = operation.requestBody?.content?.[media]?.schema?.properties || {};
                        const field =
                            Object.keys(properties).find(
                                (key) =>
                                    properties[key].format === "binary" ||
                                    properties[key].contentMediaType ||
                                    properties[key].items?.format === "binary" ||
                                    properties[key].items?.contentMediaType
                            ) || "files";
                        if ((files || []).length) form.delete(field);
                        (files || []).forEach((file, index) => {
                            const comma = file.indexOf(",");
                            const bytes = Uint8Array.from(atob(file.slice(comma + 1)), (character) =>
                                character.charCodeAt(0)
                            );
                            form.append(
                                field,
                                new Blob([bytes], { type: file.slice(5, file.indexOf(";")) }),
                                names[index] || "file"
                            );
                        });
                    }
                    options.body = form;
                } else options.body = body;
            }
        }
        return { url: url.href, options };
    };

    api.syncBody = function (template, mode, values, current) {
        if (!template) return "";
        const changed = window.dash_clientside.callback_context.triggered || [];
        if (mode !== "fields") {
            if (!controller && template.key) window.dash_clientside.set_props("openapi-send", { disabled: false });
            return changed.some((item) => item.prop_id === "openapi-template.data")
                ? template.body
                : (current ?? template.body);
        }
        if (!template.fields?.length) return template.body;
        try {
            const body = parseJSON(template.body || "{}");
            const result = body && typeof body === "object" && !Array.isArray(body) ? { ...body } : {};
            template.fields.forEach((field, index) => {
                const value = values[index];
                if (value === "" || value === undefined || value === null) {
                    delete result[field.name];
                    return;
                }
                result[field.name] = typed(value, field.schema);
            });
            if (!controller && template.key) window.dash_clientside.set_props("openapi-send", { disabled: false });
            return JSON.stringify(result, null, 2);
        } catch (error) {
            window.dash_clientside.set_props("openapi-send", { disabled: true });
            window.dash_clientside.set_props("openapi-status", {
                children: error.code ? error.message : message("invalid_json"),
            });
            return window.dash_clientside.no_update;
        }
    };

    const shellQuote = (value) => "'" + String(value).replace(/'/g, "'\\''") + "'";
    const literal = (value) => JSON.stringify(value, null, 2);

    function fileFields(operation, media) {
        const properties = operation.requestBody?.content?.[media]?.schema?.properties || {};
        return Object.entries(properties)
            .filter(
                ([, field]) =>
                    field.format === "binary" ||
                    field.contentMediaType ||
                    field.items?.format === "binary" ||
                    field.items?.contentMediaType
            )
            .map(([name]) => name);
    }

    function exampleBody(request, files, language) {
        const body = request.options.body;
        if (body === undefined) return { prefix: "", value: "" };
        if (body instanceof FormData) {
            const entries = Array.from(body.entries()).filter(([name]) => !files.includes(name));
            if (language === "javascript") {
                const lines = [
                    "const body = new FormData();",
                    ...entries.map(([name, value]) => `body.append(${literal(name)}, ${literal(value)});`),
                    ...files.map((name) => `body.append(${literal(name)}, new Blob(["example"]), "example.txt");`),
                ];
                return { prefix: lines.join("\n") + "\n", value: "body" };
            }
            if (language === "python") {
                return {
                    prefix: "",
                    value: `files=[${[...entries.map(([name, value]) => `(${literal(name)}, (None, ${literal(value)}))`), ...files.map((name) => `(${literal(name)}, ("example.txt", b"example", "text/plain"))`)].join(", ")}]`,
                };
            }
            return {
                prefix: "",
                value: [
                    ...entries.map(([name, value]) => `--form ${shellQuote(`${name}=${value}`)}`),
                    ...files.map((name) => `--form ${shellQuote(`${name}=@./example.txt`)}`),
                ].join(" \\\n  "),
            };
        }
        const text = body instanceof URLSearchParams ? body.toString() : body;
        if (language === "javascript") return { prefix: "", value: literal(text) };
        if (language === "python") {
            return {
                prefix: "",
                value: request.options.headers.get("content-type")?.includes("json")
                    ? `json=json.loads(${literal(text)})`
                    : `data=${literal(text)}.encode("utf-8")`,
            };
        }
        return { prefix: "", value: `--data-raw ${shellQuote(text)}` };
    }

    api.examples = function (operation, template, language, schemaUrl, ui) {
        labels = ui || labels;
        const grammar = language === "shell" ? "bash" : language;
        if (!operation || !template) return ["", grammar];
        try {
            const values = (template.parameters || []).map((value, index) =>
                value === "" && operation.parameters[index]?.required ? "example" : value
            );
            const bearer = Object.values(operation.securitySchemes || {}).some(
                (scheme) => scheme.type === "http" && scheme.scheme === "bearer"
            );
            const request = api.prepare(
                operation,
                values,
                template.media,
                template.body,
                "{}",
                bearer ? "YOUR_TOKEN" : "",
                [],
                [],
                schemaUrl
            );
            const headers = Object.fromEntries(request.options.headers.entries());
            const responseMedia = Object.keys(operation.responses?.["200"]?.content || {});
            const streamType = responseMedia.find((type) =>
                ["text/event-stream", "application/x-ndjson"].includes(type)
            );
            if (streamType) headers.accept = streamType;
            const body = exampleBody(request, fileFields(operation, template.media), language);
            let code;
            if (language === "javascript") {
                const parts = [`method: ${literal(operation.method)}`, `headers: ${literal(headers)}`];
                if (body.value) parts.push(`body: ${body.value}`);
                code =
                    body.prefix +
                    `const response = await fetch(${literal(request.url)}, {\n  ${parts.join(",\n  ")}\n});\nconsole.log(await response.text());`;
            } else if (language === "python") {
                const args = `${literal(operation.method)},\n    ${literal(request.url)},\n    headers=${literal(headers)}${body.value ? ",\n    " + body.value : ""},\n    timeout=(10, 60),\n    allow_redirects=False`;
                const imports = `${body.value.startsWith("json=") ? "import json\n" : ""}import requests\n\n`;
                code = streamType
                    ? `${imports}with requests.request(\n    ${args},\n    stream=True,\n) as response:\n    print(response.status_code)\n    response.encoding = "utf-8"\n    for line in response.iter_lines(chunk_size=1, decode_unicode=True):\n        print(line, flush=True)`
                    : `${imports}response = requests.request(\n    ${args},\n)\nprint(response.status_code)\nprint(response.text)`;
            } else {
                const parts = [
                    `curl${streamType ? " --no-buffer" : ""} --request ${operation.method} ${shellQuote(request.url)}`,
                    ...Object.entries(headers).map(([name, value]) => `--header ${shellQuote(`${name}: ${value}`)}`),
                ];
                if (body.value) parts.push(body.value);
                code = parts.join(" \\\n  ");
            }
            return [code, grammar];
        } catch (error) {
            return [error.code ? error.message : message("invalid_document"), grammar];
        }
    };

    api.load = async function (url, ui) {
        labels = ui || labels;
        const explorer = document.getElementById("openapi-explorer");
        if (explorer !== observedExplorer && typeof ResizeObserver !== "undefined") {
            if (resizeObserver) resizeObserver.disconnect();
            observedExplorer = explorer;
            let lastWidth = explorer?.clientWidth;
            resizeObserver = new ResizeObserver(() => {
                if (explorer?.clientWidth !== lastWidth) {
                    lastWidth = explorer?.clientWidth;
                    responsive();
                }
            });
            if (explorer) resizeObserver.observe(explorer);
        }
        if (!mediaQuery && window.matchMedia) {
            mediaQuery = window.matchMedia("(max-width: 760px)");
            mediaQuery.addEventListener("change", responsive);
        }
        responsive();
        const version = ++loadGeneration;
        reset();
        window.dash_clientside.set_props("openapi-loading", { spinning: true });
        const abort = new AbortController();
        if (schemaController) schemaController.abort();
        schemaController = abort;
        const timer = setTimeout(() => abort.abort(), 15000);
        try {
            const response = await fetch(url, { credentials: "same-origin", signal: abort.signal });
            if (!response.ok) fail("http_error", { status: response.status });
            const schema = await response.json().catch(() => fail("invalid_document"));
            if (
                !schema ||
                !schema.openapi ||
                !schema.paths ||
                Array.isArray(schema.paths) ||
                typeof schema.paths !== "object"
            )
                fail("invalid_document");
            if (version !== loadGeneration || !document.getElementById("openapi-explorer"))
                return [window.dash_clientside.no_update, window.dash_clientside.no_update];
            return [schema, ""];
        } catch (error) {
            if (version !== loadGeneration || !document.getElementById("openapi-explorer"))
                return [window.dash_clientside.no_update, window.dash_clientside.no_update];
            return [
                null,
                error.name === "AbortError"
                    ? message("timeout", { seconds: 15 })
                    : error.code
                      ? error.message
                      : message("network_error"),
            ];
        } finally {
            clearTimeout(timer);
            if (schemaController === abort) schemaController = null;
            if (version === loadGeneration && document.getElementById("openapi-explorer")) {
                window.dash_clientside.set_props("openapi-loading", { spinning: false });
            }
        }
    };

    api.cancel = function () {
        if (controller) controller.abort();
        return "";
    };

    api.executeAuthorized = function (clicks, operation, values, media, body, auth, files, names, schemaUrl, ui) {
        auth = auth || {};
        return api.execute(
            clicks,
            operation,
            values,
            media,
            body,
            auth.headers || {},
            auth.token || "",
            files,
            names,
            schemaUrl,
            ui
        );
    };

    api.execute = async function (clicks, operation, values, media, body, headers, token, files, names, schemaUrl, ui) {
        labels = ui || labels;
        reset();
        const current = generation;
        const empty = ["", "", "", "", true];
        const triggered = window.dash_clientside.callback_context.triggered || [];
        if (!operation || !clicks || !triggered.some((item) => item.prop_id === "openapi-send.n_clicks")) {
            if (document.getElementById("openapi-explorer"))
                window.dash_clientside.set_props("openapi-files", { contents: null, filename: null });
            busy(false, !operation);
            return empty;
        }
        const abort = (controller = new AbortController());
        const start = performance.now();
        let timedOut = false;
        let result = empty;
        let bytes = 0;
        let partial = "";
        let responseHeaders = "";
        const timer = setTimeout(() => {
            timedOut = true;
            abort.abort();
        }, 60000);
        busy(true);
        try {
            const request = api.prepare(operation, values, media, body, headers, token, files, names, schemaUrl);
            const response = await fetch(request.url, { ...request.options, signal: abort.signal });
            if (current !== generation || !document.getElementById("openapi-explorer"))
                return Array(5).fill(window.dash_clientside.no_update);
            responseHeaders = JSON.stringify(Object.fromEntries(response.headers.entries()), null, 2);
            const type = response.headers.get("content-type") || "";
            window.dash_clientside.set_props("openapi-response", {
                language: type.includes("json") ? "json" : "plain",
            });
            const textual = /json|text|xml|javascript|yaml/.test(type);
            const parts = [];
            const decoder = new TextDecoder();
            let text = "";
            let truncated = false;
            let lastPaint = 0;
            if (response.body) {
                const reader = response.body.getReader();
                while (true) {
                    const chunk = await reader.read();
                    if (chunk.done) break;
                    const remaining = limit - bytes;
                    const value = chunk.value.subarray(0, remaining);
                    parts.push(value);
                    bytes += value.byteLength;
                    if (textual) text += decoder.decode(value, { stream: true });
                    partial = text;
                    if (current !== generation || !document.getElementById("openapi-explorer")) {
                        abort.abort();
                        return Array(5).fill(window.dash_clientside.no_update);
                    }
                    if (textual && performance.now() - lastPaint > 100) {
                        window.dash_clientside.set_props("openapi-response", { code: text });
                        window.dash_clientside.set_props("openapi-status", {
                            children: `${response.status} ${response.statusText} · ${bytes} B · ${message("streaming")}`,
                        });
                        lastPaint = performance.now();
                    }
                    if (bytes >= limit) {
                        truncated = true;
                        await reader.cancel();
                        break;
                    }
                }
            }
            if (textual) {
                text += decoder.decode();
                if (type.includes("json")) {
                    try {
                        text = JSON.stringify(JSON.parse(text), null, 2);
                    } catch (_) {
                        /* Raw invalid/truncated JSON remains inspectable. */
                    }
                }
            } else text = `${message("binary")} · ${type || "application/octet-stream"} · ${bytes} B`;
            if (current !== generation || !document.getElementById("openapi-explorer"))
                return Array(5).fill(window.dash_clientside.no_update);
            if (!truncated)
                download = URL.createObjectURL(new Blob(parts, { type: type || "application/octet-stream" }));
            result = [
                `${request.options.method} ${new URL(request.url).pathname} · ${response.status} ${response.statusText} · ${Math.round(performance.now() - start)} ms · ${bytes} B${truncated ? " · " + message("limited") : ""}`,
                text,
                responseHeaders,
                download || "",
                !download,
            ];
        } catch (error) {
            result = [
                error.name === "AbortError"
                    ? timedOut
                        ? message("timeout", { seconds: 60 })
                        : message("cancelled")
                    : error.code
                      ? error.message
                      : message("network_error"),
                partial,
                responseHeaders,
                "",
                true,
            ];
        } finally {
            clearTimeout(timer);
            if (current === generation) {
                controller = null;
                busy(false);
            }
        }
        return current === generation && document.getElementById("openapi-explorer")
            ? result
            : Array(5).fill(window.dash_clientside.no_update);
    };

    const observer = new MutationObserver(() => {
        if (observedExplorer && !document.getElementById("openapi-explorer")) {
            resizeObserver.disconnect();
            resizeObserver = null;
            observedExplorer = null;
        }
        if ((controller || download || schemaController) && !document.getElementById("openapi-explorer")) {
            reset();
            loadGeneration += 1;
            if (schemaController) schemaController.abort();
            schemaController = null;
        }
    });
    observer.observe(document.documentElement, { childList: true, subtree: true });
})();
