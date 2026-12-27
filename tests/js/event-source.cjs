const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');

const parser = import('eventsource-parser');
const compiled = ts.transpileModule(fs.readFileSync('src/utils/eventSource.ts', 'utf8'), {
    compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020},
}).outputText;
const settle = async () => { for (let i = 0; i < 30; i++) await Promise.resolve(); };

async function harness(options = {}) {
    let nextTimer = 0;
    const timers = new Map();
    const requests = [];
    const sources = [];
    const updates = [];
    const state = {};
    const document = {visibilityState: 'visible'};
    const modules = {'eventsource-parser': await parser};
    const context = {
        exports: {}, require: id => modules[id], Error, Headers, TextDecoder, AbortController,
        document, Math: Object.assign(Object.create(Math), {random: () => 0}),
        setTimeout: (callback, delay) => { timers.set(++nextTimer, {callback, delay}); return nextTimer; },
        clearTimeout: timer => timers.delete(timer),
        fetch: (url, init) => new Promise((resolve, reject) => requests.push({url, init, resolve, reject})),
        EventSource: class {
            constructor(url, options) { this.url = url; this.options = options; this.listeners = {}; sources.push(this); }
            addEventListener(name, listener) { this.listeners[name] = listener; }
            close() { this.closed = true; }
        },
    };
    vm.runInNewContext(compiled, context);
    const props = {url: '/events', headers: {}, ...options};
    const connection = new context.exports.EventSourceSubscription(props, update => {
        const snapshot = JSON.parse(JSON.stringify(update));
        updates.push(snapshot);
        Object.assign(state, snapshot);
    });
    const runTimer = delay => {
        const entry = [...timers].find(([, timer]) => timer.delay === delay);
        assert.ok(entry, `Missing ${delay}ms timer: ${JSON.stringify([...timers])}`);
        timers.delete(entry[0]); entry[1].callback();
    };
    const respond = (index, text, status = 200, type = 'text/event-stream') => {
        requests[index].resolve(new Response(status === 204 ? null : text, {status, headers: {'Content-Type': type}}));
    };
    return {connection, props, requests, sources, updates, state, document, timers, runTimer, respond,
        Subscription: context.exports.EventSourceSubscription};
}

test('incremental SSE parsing preserves empty data, inherited IDs, named events and split UTF-8/CRLF', async () => {
    const h = await harness({events: ['ping', 'ping', 'message'], streamDataThrottle: 0});
    h.connection.open();
    const bytes = new TextEncoder().encode('\ufeffid: 1\r\nevent: ping\r\ndata: 你好\r\ndata: world\r\n\r\ndata:\r\n\r\nevent: ignored\ndata: NO\n\nid: 2\n\ndata: inherited\n\nid:\n\ndata: cleared\n\n: keepalive\n\ndata: unfinished');
    h.requests[0].resolve(new Response(new ReadableStream({start(controller) {
        for (const byte of bytes) controller.enqueue(Uint8Array.of(byte));
        controller.close();
    }}), {headers: {'Content-Type': 'text/event-stream; charset=utf-8'}}));
    for (let i = 0; i < bytes.length; i++) await settle();
    const messages = h.updates.filter(x => x.message).map(x => x.message);
    assert.deepEqual(messages.map(x => [x.event, x.id, x.data]), [
        ['ping', '1', '你好\nworld'], ['message', '1', ''],
        ['message', '2', 'inherited'], ['message', '', 'cleared'],
    ]);
    assert.deepEqual(messages.map(x => x.sequence), [1, 2, 3, 4]);
    assert.equal(h.state.streamData, '你好\nworldinheritedcleared');
    assert.equal(h.state.status, 'DISCONNECTED');
    h.connection.dispose();
});

test('reconnect resumes cursor and accumulated text; empty id removes the initial cursor', async () => {
    const h = await harness({autoReconnect: true, headers: {'Last-Event-ID': 'initial'}, reconnectDelay: 10});
    h.connection.open();
    h.respond(0, 'retry: 25\nid: 7\ndata: a\n\n'); await settle();
    assert.equal(h.state.streamData, 'a');
    h.runTimer(25); await settle();
    assert.equal(h.requests[1].init.headers.get('Last-Event-ID'), '7');
    h.respond(1, 'id:\n\ndata: b\n\n'); await settle();
    assert.equal(h.state.streamData, 'ab');
    h.runTimer(25); await settle();
    assert.equal(h.requests[2].init.headers.has('Last-Event-ID'), false);
    h.connection.close();
    h.connection.open();
    assert.equal(h.state.streamData, '');
    assert.equal(h.requests[3].init.headers.get('Last-Event-ID'), 'initial');
    h.connection.dispose();
});

test('ID-only blocks publish a cursor without creating a message', async () => {
    const h = await harness({messageThrottle: 20});
    h.connection.open();
    let stream;
    h.requests[0].resolve(new Response(new ReadableStream({start(c) {stream = c;}}), {headers: {'Content-Type': 'text/event-stream'}}));
    stream.enqueue(new TextEncoder().encode('id: cursor\n\n')); await settle();
    h.runTimer(20);
    assert.equal(h.state.lastEventId, 'cursor');
    assert.equal(h.state.message, undefined);
    h.connection.dispose();
});

test('old request errors and responses cannot close or update a new connection', async () => {
    for (const mode of ['reject', 'resolve']) {
        const h = await harness({autoReconnect: true});
        h.connection.open(); h.connection.open();
        assert.equal(h.requests[0].init.signal.aborted, true);
        if (mode === 'reject') h.requests[0].reject(new Error('stale'));
        else h.respond(0, 'data: stale\n\n');
        await settle();
        assert.equal(h.requests[1].init.signal.aborted, false);
        assert.equal(h.state.errorEvent, null);
        h.respond(1, 'data: current\n\n'); await settle();
        assert.equal(h.state.streamData, 'current');
        h.connection.dispose();
        assert.equal(h.timers.size, 0);
    }
});

test('server retry hints respect reconnectMaxDelay', async () => {
    const h = await harness({autoReconnect: true, reconnectMaxDelay: 25});
    h.connection.open();
    h.respond(0, 'retry: 120000\ndata: hello\n\n');
    await settle();
    h.runTimer(25);
    assert.equal(h.requests.length, 2);
    h.connection.dispose();
});

test('stream retention is bounded by default, opt-out and surrogate safe', async () => {
    for (const [limit, length] of [[undefined, 1048576], [0, 1048577], [2, 1]]) {
        const h = await harness({headers: undefined, streamDataMaxLength: limit});
        h.connection.open();
        const send = data => h.sources[0].listeners.message({data, lastEventId: ''});
        send('a'.repeat(1048574) + '\uD840\uDC00');
        send('b');
        h.connection.close();
        assert.equal(h.state.streamData.length, length);
        assert.ok(h.state.streamData.endsWith('b'));
        h.connection.dispose();
    }
});

test('retry backoff is capped and only transient responses are retried', async () => {
    const h = await harness({autoReconnect: true, reconnectRetries: 3, reconnectDelay: 10, reconnectMaxDelay: 25});
    h.connection.open();
    for (const [index, delay] of [[0, 10], [1, 20], [2, 25]]) {
        h.respond(index, 'unavailable', 503); await settle(); h.runTimer(delay);
    }
    h.respond(3, 'unavailable', 503); await settle();
    assert.equal(h.requests.length, 4);
    assert.equal(h.state.status, 'DISCONNECTED');
    assert.equal(h.timers.size, 0);
    h.connection.dispose();
    for (const [status, type] of [[204, 'text/event-stream'], [401, 'text/event-stream'], [200, 'text/html']]) {
        const c = await harness({autoReconnect: true});
        c.connection.open(); c.respond(0, '', status, type); await settle();
        assert.equal(c.state.status, 'DISCONNECTED');
        assert.equal(c.timers.size, 0);
        c.connection.dispose();
    }
});

test('POST replay requires an explicit idempotency opt-in', async () => {
    for (const allowed of [false, true]) {
        const h = await harness({method: 'POST', body: {prompt: 'hello'}, autoReconnect: true, retryUnsafeMethods: allowed});
        h.connection.open();
        assert.equal(h.requests[0].init.body, '{"prompt":"hello"}');
        assert.equal(h.requests[0].init.headers.get('Content-Type'), 'application/json');
        h.respond(0, '', 503); await settle();
        assert.equal(h.timers.size, allowed ? 1 : 0);
        h.connection.dispose();
    }
});

test('visibility never silently replays an unsafe request without opt-in', async () => {
    const h = await harness({method: 'POST', body: 'prompt', openWhenHidden: false});
    h.connection.open();
    h.document.visibilityState = 'hidden'; h.connection.visibilityChanged();
    h.document.visibilityState = 'visible'; h.connection.visibilityChanged();
    assert.equal(h.requests.length, 1);
    assert.equal(h.state.status, 'DISCONNECTED');
    h.connection.dispose();
});

test('mounting hidden defers connection until visible and respects manual close', async () => {
    const h = await harness({openWhenHidden: false});
    h.document.visibilityState = 'hidden'; h.connection.open();
    assert.equal(h.requests.length, 0);
    h.document.visibilityState = 'visible'; h.connection.visibilityChanged();
    assert.equal(h.requests.length, 1);
    h.connection.dispose();
});

test('React StrictMode setup-cleanup-setup keeps the new subscription alive', async () => {
    const h = await harness({headers: undefined});
    const effects = [];
    const published = [];
    h.document.addEventListener = () => {};
    h.document.removeEventListener = () => {};
    const react = {
        createElement: (tag, props) => ({tag, props}),
        useRef: value => ({current: value}),
        useEffectEvent: callback => callback,
        useEffect: callback => effects.push(callback),
    };
    const code = ts.transpileModule(fs.readFileSync('src/components/fragments/EventSource.tsx', 'utf8'), {
        compilerOptions: {module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.React, esModuleInterop: true},
    }).outputText;
    const context = {exports: {}, document: h.document, require: name => ({
        react,
        'utils/antd': {stripDashMetaProps: items => Object.fromEntries(Object.entries(items).filter(([k]) => !['key', 'setProps', 'loading_state', 'componentPath', '_dashprivate_layout', 'persistence', 'persisted_props', 'persistence_type'].includes(k)))},
        'utils/dash3': {getLoadingState: () => false},
        'utils/eventSource': {EventSourceSubscription: h.Subscription},
    })[name]};
    vm.runInNewContext(code, context);
    context.exports.default({url: '/events', setProps: update => published.push(update)});
    const cleanups = effects.map(effect => effect());
    for (const cleanup of cleanups) cleanup?.();
    const secondCleanups = effects.map(effect => effect());
    assert.equal(h.sources.length, 2);
    assert.equal(h.sources[0].closed, true);
    h.sources[1].onopen(); h.sources[1].listeners.message({data: 'alive', lastEventId: '1'});
    assert.ok(published.some(x => x.data === 'alive'));
    const count = published.length;
    h.sources[0].listeners.message({data: 'old', lastEventId: '0'});
    assert.equal(published.length, count);
    for (const cleanup of secondCleanups) cleanup?.();
    assert.equal(h.timers.size, 0);
});

test('visibility resumes a paused subscription but never a manually closed or disposed one', async () => {
    const h = await harness({openWhenHidden: false});
    h.connection.open();
    let stream;
    h.requests[0].resolve(new Response(new ReadableStream({start(c) {stream = c;}}), {headers: {'Content-Type': 'text/event-stream'}}));
    stream.enqueue(new TextEncoder().encode('id: 2\ndata: a\n\n')); await settle();
    h.document.visibilityState = 'hidden'; h.connection.visibilityChanged();
    assert.equal(h.state.streamData, 'a');
    assert.equal(h.requests[0].init.signal.aborted, true);
    h.document.visibilityState = 'visible'; h.connection.visibilityChanged();
    assert.equal(h.requests[1].init.headers.get('Last-Event-ID'), '2');
    h.connection.close();
    h.document.visibilityState = 'hidden'; h.connection.visibilityChanged();
    h.document.visibilityState = 'visible'; h.connection.visibilityChanged();
    assert.equal(h.requests.length, 2);
    h.connection.dispose();
    const count = h.updates.length;
    h.respond(1, 'data: old\n\n'); await settle();
    assert.equal(h.updates.length, count);
});

test('batching retains ordered messages and flushes bounded batches without per-event updates', async () => {
    const h = await harness({messageThrottle: 100, messageBatchSize: 2, streamDataMaxLength: 3});
    h.connection.open();
    h.respond(0, 'id: 1\ndata: ab\n\nid: 2\ndata: cd\n\nid: 3\ndata: ef\n\n'); await settle();
    const batches = h.updates.filter(x => x.messages);
    assert.deepEqual(batches.map(x => x.messages.map(m => m.data)), [['ab', 'cd'], ['ef']]);
    assert.equal(h.updates.filter(x => x.message).length, 2);
    assert.equal(h.state.streamData, 'def');
    assert.equal(h.state.lastEventId, '3');
    assert.equal(h.timers.size, 0);
    h.connection.dispose();
});

test('accumulation can be disabled and publication settings do not reconnect', async () => {
    const h = await harness({streamDataEnabled: false});
    h.connection.open();
    let stream;
    h.requests[0].resolve(new Response(new ReadableStream({start(c) {stream = c;}}), {headers: {'Content-Type': 'text/event-stream'}}));
    stream.enqueue(new TextEncoder().encode('data: a\n\n')); await settle();
    assert.equal(h.state.streamData, '');
    assert.equal(h.state.data, 'a');
    h.connection.updatePublication({...h.props, streamDataEnabled: true, streamDataThrottle: 0});
    stream.enqueue(new TextEncoder().encode('data: b\n\n')); await settle();
    assert.equal(h.state.streamData, 'b');
    assert.equal(h.requests.length, 1);
    h.connection.dispose();
});

test('oversized events terminate without retrying; native GET filters names without duplicate message listeners', async () => {
    const h = await harness({maxEventSize: 8, autoReconnect: true});
    h.connection.open(); h.respond(0, 'data: 123456789\n\n'); await settle();
    assert.equal(h.state.status, 'DISCONNECTED');
    assert.match(h.state.errorEvent.message, /buffer|maxEventSize/);
    assert.equal(h.timers.size, 0); h.connection.dispose();
    const n = await harness({headers: undefined, events: ['message', 'ping', 'ping'], withCredentials: true});
    n.connection.open();
    assert.equal(n.requests.length, 0);
    const source = n.sources[0];
    assert.deepEqual(Object.keys(source.listeners).sort(), ['message', 'ping']);
    source.onopen(); source.listeners.ping({data: '', lastEventId: '1'});
    assert.equal(n.state.message.data, '');
    assert.equal(source.options.withCredentials, true);
    source.onerror();
    assert.equal(source.closed, true);
    assert.equal(n.state.status, 'DISCONNECTED');
    n.connection.dispose();
});
