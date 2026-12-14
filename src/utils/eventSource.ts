import { createParser } from "eventsource-parser";
import type { EventSourceMessage, EventSourceProps, EventSourceStatus } from "props/extensions/EventSource";

type Publish = (updates: Partial<EventSourceProps>) => void;

export const DEFAULT_STREAM_LIMIT = 1048576;

function retainedText(text: string, limit = DEFAULT_STREAM_LIMIT) {
    if (limit === 0) return text;
    const max = Number.isSafeInteger(limit) && limit > 0 ? limit : DEFAULT_STREAM_LIMIT;
    if (text.length <= max) return text;
    const start = text.length - max;
    // Never publish half a surrogate pair at the truncation boundary.
    const unit = text.charCodeAt(start);
    return text.slice(unit >= 0xdc00 && unit <= 0xdfff ? start + 1 : start);
}

class StreamError extends Error {
    constructor(
        message: string,
        readonly retryable = false
    ) {
        super(message);
        this.name = "EventSourceError";
    }
}

/** Owns one subscription; reconnects replace transports, not subscription state. */
export class EventSourceSubscription {
    private source?: globalThis.EventSource;
    private controller?: AbortController;
    private retryTimer?: ReturnType<typeof setTimeout>;
    private textTimer?: ReturnType<typeof setTimeout>;
    private messageTimer?: ReturnType<typeof setTimeout>;
    private generation = 0;
    private active = false;
    private disposed = false;
    private paused = false;
    private attempted = false;
    private retries = 0;
    private retryDelay?: number;
    private cursor = "";
    private cursorReceived = false;
    private cursorDirty = false;
    private text = "";
    private textDirty = false;
    private sequence = 0;
    private pending: EventSourceMessage[] = [];
    private status?: EventSourceStatus;

    constructor(
        private options: EventSourceProps,
        private publish: Publish
    ) {}

    updatePublication(options: EventSourceProps) {
        const wasEnabled = this.options.streamDataEnabled !== false;
        this.flushMessages();
        this.options = options;
        if (wasEnabled && options.streamDataEnabled === false) {
            clearTimeout(this.textTimer);
            this.textTimer = undefined;
            this.text = "";
            this.textDirty = false;
            this.emit({ streamData: "" });
        } else if (options.streamDataEnabled !== false) {
            const retained = retainedText(this.text, options.streamDataMaxLength);
            if (retained !== this.text) {
                this.text = retained;
                this.textDirty = true;
            }
            this.flushText();
        }
    }

    private emit(updates: Partial<EventSourceProps>) {
        if (!this.disposed) this.publish(updates);
    }

    private setStatus(status: EventSourceStatus) {
        if (this.status !== status) {
            this.status = status;
            this.emit({ status });
        }
    }

    private stopTransport() {
        this.generation += 1;
        clearTimeout(this.retryTimer);
        this.retryTimer = undefined;
        this.source?.close();
        this.source = undefined;
        this.controller?.abort();
        this.controller = undefined;
    }

    open() {
        this.stopTransport();
        this.clearPublication();
        this.active = true;
        this.paused = false;
        this.attempted = false;
        this.retries = 0;
        this.retryDelay = undefined;
        this.cursor = "";
        this.cursorReceived = false;
        this.cursorDirty = false;
        this.text = "";
        this.emit({ streamData: "", lastEventId: "", errorEvent: null });
        this.connect();
    }

    close() {
        this.active = false;
        this.paused = false;
        this.stopTransport();
        this.flushMessages();
        this.flushText();
        this.setStatus("DISCONNECTED");
    }

    visibilityChanged() {
        if (!this.active || this.options.openWhenHidden !== false) return;
        if (document.visibilityState === "hidden") {
            this.paused = true;
            this.stopTransport();
            this.flushMessages();
            this.flushText();
            this.setStatus("DISCONNECTED");
        } else if (this.paused) {
            this.paused = false;
            if (!this.attempted || this.canReplay()) this.connect();
            else this.close();
        }
    }

    private canReplay() {
        const method = (this.options.method ?? "GET").toUpperCase();
        return method === "GET" || method === "HEAD" || this.options.retryUnsafeMethods === true;
    }

    dispose() {
        this.disposed = true;
        this.active = false;
        this.stopTransport();
        this.clearPublication();
    }

    private clearPublication() {
        clearTimeout(this.textTimer);
        clearTimeout(this.messageTimer);
        this.textTimer = undefined;
        this.messageTimer = undefined;
        this.textDirty = false;
        this.pending = [];
        this.cursorDirty = false;
    }

    private flushText = () => {
        clearTimeout(this.textTimer);
        this.textTimer = undefined;
        if (!this.textDirty) return;
        this.textDirty = false;
        this.emit({ streamData: this.text });
    };

    private flushMessages = () => {
        clearTimeout(this.messageTimer);
        this.messageTimer = undefined;
        if (!this.pending.length) {
            if (this.cursorDirty) this.emit({ lastEventId: this.cursor });
            this.cursorDirty = false;
            return;
        }
        const messages = this.pending;
        this.pending = [];
        this.cursorDirty = false;
        const message = messages[messages.length - 1];
        this.emit({ messages, message, data: message.data, event: message.event, lastEventId: this.cursor });
    };

    private receive(data: string, event: string, id: string) {
        this.retries = 0;
        this.setCursor(id);
        if (event !== "message" && !this.options.events?.includes(event)) return;
        if (data.length > (this.options.maxEventSize ?? 1048576))
            throw new StreamError("SSE event exceeds maxEventSize");
        const message: EventSourceMessage = { data, event, id, timestamp: Date.now(), sequence: ++this.sequence };
        if (this.options.streamDataEnabled !== false) {
            this.text = retainedText(this.text + data, this.options.streamDataMaxLength);
            this.textDirty = true;
            const delay = Math.max(0, this.options.streamDataThrottle ?? 50);
            if (!delay) this.flushText();
            else if (!this.textTimer) this.textTimer = setTimeout(this.flushText, delay);
        }
        const delay = Math.max(0, this.options.messageThrottle ?? 0);
        if (!delay) {
            clearTimeout(this.messageTimer);
            this.messageTimer = undefined;
            this.cursorDirty = false;
            this.emit({ message, data, event, lastEventId: this.cursor });
        } else {
            this.pending.push(message);
            if (this.pending.length >= Math.max(1, this.options.messageBatchSize ?? 100)) this.flushMessages();
            else if (!this.messageTimer) this.messageTimer = setTimeout(this.flushMessages, delay);
        }
    }

    private setCursor(id: string) {
        this.cursorReceived = true;
        if (this.cursor !== id) {
            this.cursor = id;
            this.cursorDirty = true;
            if (!this.messageTimer)
                this.messageTimer = setTimeout(this.flushMessages, Math.max(0, this.options.messageThrottle ?? 0));
        }
    }

    private failed(error?: unknown, retryable = true) {
        this.stopTransport();
        this.flushMessages();
        this.flushText();
        this.emit({ lastEventId: this.cursor });
        if (error)
            this.emit({
                errorEvent: {
                    name: error instanceof Error ? error.name : "EventSourceError",
                    message: error instanceof Error ? error.message : "SSE connection failed",
                    timestamp: Date.now(),
                },
            });
        const limit = this.options.reconnectRetries ?? Infinity;
        if (!retryable || !this.canReplay() || !this.options.autoReconnect || this.retries >= limit) {
            this.active = false;
            this.setStatus("DISCONNECTED");
            return;
        }
        const base = Math.max(0, this.retryDelay ?? this.options.reconnectDelay ?? 1000);
        const cap = Math.max(0, this.options.reconnectMaxDelay ?? 30000);
        const delay = Math.min(cap, base * 2 ** Math.min(this.retries++, 30));
        this.setStatus("CONNECTING");
        this.retryTimer = setTimeout(() => this.connect(), Math.min(cap, delay * (1 + Math.random() * 0.2)));
    }

    private connect() {
        if (!this.active || this.disposed) return;
        if (this.options.openWhenHidden === false && document.visibilityState === "hidden") {
            this.paused = true;
            this.setStatus("DISCONNECTED");
            return;
        }
        const generation = this.generation;
        this.attempted = true;
        const current = () => !this.disposed && this.active && this.generation === generation;
        this.setStatus("CONNECTING");
        const { url, method = "GET", headers, body, withCredentials, autoReconnect } = this.options;
        const normalizedMethod = method.toUpperCase();
        const useFetch =
            normalizedMethod !== "GET" ||
            headers !== undefined ||
            body != null ||
            autoReconnect ||
            this.cursorReceived ||
            this.options.openWhenHidden === false;
        if (!useFetch) {
            try {
                const source = new globalThis.EventSource(url, { withCredentials });
                this.source = source;
                source.onopen = () => {
                    if (current()) this.setStatus("CONNECTED");
                };
                source.onerror = () => {
                    if (current()) this.failed(new StreamError("SSE connection closed"));
                };
                for (const event of new Set(["message", ...(this.options.events ?? [])])) {
                    source.addEventListener(event, (message: MessageEvent<string>) => {
                        if (!current()) return;
                        try {
                            this.receive(message.data, event, message.lastEventId);
                        } catch (error) {
                            this.failed(error, false);
                        }
                    });
                }
            } catch (error) {
                if (current()) this.failed(error, false);
            }
            return;
        }
        const controller = new AbortController();
        this.controller = controller;
        const read = async () => {
            let reader: ReadableStreamDefaultReader<Uint8Array> | undefined;
            try {
                let requestHeaders: Headers;
                try {
                    requestHeaders = new Headers(headers ?? {});
                } catch {
                    throw new StreamError("Invalid SSE request headers");
                }
                if (!this.cursorReceived) this.cursor = requestHeaders.get("Last-Event-ID") ?? "";
                requestHeaders.set("Accept", "text/event-stream");
                const jsonBody = body != null && typeof body !== "string";
                if (jsonBody && !requestHeaders.has("Content-Type"))
                    requestHeaders.set("Content-Type", "application/json");
                // An observed protocol cursor overrides any application-provided initial cursor.
                if (this.cursor) requestHeaders.set("Last-Event-ID", this.cursor);
                else if (this.cursorReceived) requestHeaders.delete("Last-Event-ID");
                const response = await fetch(url, {
                    method: normalizedMethod,
                    headers: requestHeaders,
                    body:
                        normalizedMethod === "GET" || normalizedMethod === "HEAD"
                            ? undefined
                            : jsonBody
                              ? JSON.stringify(body)
                              : (body as string | null | undefined),
                    credentials: withCredentials ? "include" : "same-origin",
                    cache: "no-store",
                    signal: controller.signal,
                });
                if (!current()) return;
                if (response.status === 204) {
                    this.failed(undefined, false);
                    return;
                }
                if (response.status !== 200)
                    throw new StreamError(
                        `SSE request failed: HTTP ${response.status}`,
                        response.status === 408 || response.status === 429 || response.status >= 500
                    );
                if (response.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase() !== "text/event-stream")
                    throw new StreamError("SSE response must use Content-Type: text/event-stream");
                if (!response.body) throw new StreamError("ReadableStream is not available on the SSE response");
                this.setStatus("CONNECTED");
                const parser = createParser({
                    maxBufferSize: this.options.maxEventSize ?? 1048576,
                    onId: (id) => {
                        if (current()) this.setCursor(id);
                    },
                    onRetry: (delay) => {
                        if (current()) this.retryDelay = delay;
                    },
                    onEvent: (event) => {
                        if (current()) this.receive(event.data, event.event || "message", this.cursor);
                    },
                    onError: (error) => {
                        if (error.type === "max-buffer-size-exceeded") throw new StreamError(error.message);
                    },
                });
                reader = response.body.getReader();
                const decoder = new TextDecoder();
                while (current()) {
                    const { done, value } = await reader.read();
                    if (!current()) return;
                    if (done) {
                        parser.feed(decoder.decode());
                        break;
                    }
                    parser.feed(decoder.decode(value, { stream: true }));
                }
                if (current()) this.failed();
            } catch (error) {
                if (current() && !controller.signal.aborted)
                    this.failed(error, !(error instanceof StreamError) || error.retryable);
            } finally {
                if (reader) {
                    await reader.cancel().catch(() => {});
                    reader.releaseLock();
                } else controller.abort();
            }
        };
        void read();
    }
}
