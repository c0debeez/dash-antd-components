import React, { useCallback, useContext, useEffect, useRef, useState } from "react";
import ConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import CheckOutlined from "@ant-design/icons/CheckOutlined";
import DoubleRightOutlined from "@ant-design/icons/DoubleRightOutlined";
import { SliderCaptchaProps } from "props/extensions/SliderCaptcha";
import { renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import "./SliderCaptcha.css";

const SliderCaptcha = (props: SliderCaptchaProps) => {
    const {
        value = false,
        disabled,
        size,
        text,
        successText,
        icon,
        successIcon,
        n_success = 0,
        duration: _duration,
        classNames = {},
        styles = {},
        className,
        style,
        loading_state,
        setProps,
        dir,
        ...rest
    } = props;
    void _duration;
    const { onChange, ...attributes } = rest as typeof rest & { onChange?: (value: boolean) => void };
    const config = useContext(ConfigProvider.ConfigContext);
    const { componentDisabled, componentSize } = ConfigProvider.useConfig();
    const { token } = antdTheme.useToken();
    const root = useRef<HTMLDivElement>(null);
    const handle = useRef<HTMLButtonElement>(null);
    const drag = useRef<{ pointer: number; x: number; width: number; rtl: boolean } | null>(null);
    const started = useRef<number | null>(null);
    const current = useRef({ passed: value, progress: value ? 1 : 0, moving: false });
    const [state, setState] = useState(current.current);
    const update = useCallback((next: Partial<typeof state>) => {
        current.current = { ...current.current, ...next };
        setState(current.current);
    }, []);
    const previousValue = useRef(value);
    const count = useRef(n_success);
    count.current = Math.max(count.current, n_success);
    const { passed, progress, moving } = state;
    const resolvedSize = size ?? componentSize ?? "middle";
    const height =
        resolvedSize === "small"
            ? token.controlHeightSM
            : resolvedSize === "large"
              ? token.controlHeightLG
              : token.controlHeight;
    const [handleWidth, setHandleWidth] = useState(height);
    const [canDrag, setCanDrag] = useState(true);
    const direction = dir || config.direction || "ltr";
    const isDisabled = disabled ?? componentDisabled ?? false;
    const english = config.locale?.locale?.startsWith("en");
    const hint = text ?? (english ? "Hold and drag to the end" : "按住滑块，拖动到末端");
    const success = successText ?? (english ? "Verified" : "验证通过");

    const cancel = useCallback(() => {
        const pointer = drag.current?.pointer;
        drag.current = null;
        if (pointer !== undefined && handle.current?.hasPointerCapture(pointer))
            handle.current.releasePointerCapture(pointer);
        started.current = null;
        update({ moving: false, progress: current.current.passed ? 1 : 0 });
    }, [update]);
    useEffect(() => {
        if (previousValue.current !== value) {
            previousValue.current = value;
            current.current = { ...current.current, passed: value };
        }
        cancel();
        // Reset only when the controlled value or interaction constraints change.
    }, [value, isDisabled, direction, cancel]);
    useEffect(() => {
        let width = root.current?.clientWidth;
        let previousHandleWidth = handle.current?.offsetWidth;
        const observer = new ResizeObserver(() => {
            const next = root.current?.clientWidth;
            const nextHandleWidth = handle.current?.offsetWidth ?? 40;
            if ((next !== width || nextHandleWidth !== previousHandleWidth) && drag.current) cancel();
            width = next;
            previousHandleWidth = nextHandleWidth;
            setHandleWidth(nextHandleWidth);
            setCanDrag((next ?? 0) > nextHandleWidth);
        });
        if (root.current) observer.observe(root.current);
        if (handle.current) observer.observe(handle.current);
        return () => observer.disconnect();
    }, [cancel]);

    const complete = () => {
        if (current.current.passed || isDisabled || !canDrag) return;
        current.current = { ...current.current, passed: true };
        const elapsed = Math.max(0, Math.round(performance.now() - (started.current ?? performance.now())));
        cancel();
        count.current += 1;
        onChange?.(true);
        setProps?.({ value: true, duration: elapsed, n_success: count.current });
    };
    const move = (event: React.PointerEvent<HTMLButtonElement>) => {
        const active = drag.current;
        if (!active || active.pointer !== event.pointerId) return;
        const distance = (event.clientX - active.x) * (active.rtl ? -1 : 1);
        const next = Math.min(1, Math.max(0, distance / active.width));
        update({ progress: next });
        if (next >= 1) complete();
    };
    const color = passed ? token.colorTextLightSolid : token.colorTextSecondary;
    const unavailable = isDisabled || !canDrag;
    return (
        <div
            {...attributes}
            ref={root}
            dir={direction}
            className={["dac-slider-captcha", className, classNames.root].filter(Boolean).join(" ")}
            style={
                {
                    background: token.colorFillTertiary,
                    color,
                    border: `1px solid ${token.colorBorder}`,
                    borderRadius: token.borderRadius,
                    height,
                    "--dac-captcha-size": `${height}px`,
                    "--dac-captcha-focus": token.colorPrimary,
                    "--dac-captcha-text": token.colorTextSecondary,
                    "--dac-captcha-shine": token.colorTextLightSolid,
                    ...style,
                    ...styles.root,
                } as React.CSSProperties
            }
            aria-disabled={unavailable}
            data-completed={passed}
            data-dragging={moving}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <div
                className={["dac-slider-captcha__track", classNames.track].filter(Boolean).join(" ")}
                style={{
                    background: token.colorSuccess,
                    // Overlap the handle center, never its rounded outer edge, even after completion.
                    width: `calc((100% - ${handleWidth}px) * ${progress} + ${progress ? handleWidth / 2 : 0}px)`,
                    ...styles.track,
                }}
            />
            <div
                className={["dac-slider-captcha__text", classNames.text].filter(Boolean).join(" ")}
                style={{ paddingInline: handleWidth + token.paddingXXS, ...styles.text }}
                aria-live="polite"
            >
                <span className={passed ? undefined : "dac-slider-captcha__hint"}>{passed ? success : hint}</span>
            </div>
            <button
                ref={handle}
                type="button"
                role="slider"
                aria-label={props["aria-label"] ?? (passed ? success : hint)}
                aria-labelledby={props["aria-labelledby"]}
                aria-describedby={props["aria-describedby"]}
                aria-invalid={props["aria-invalid"]}
                aria-required={props["aria-required"]}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.round(progress * 100)}
                aria-valuetext={passed ? success : `${Math.round(progress * 100)}%`}
                aria-disabled={unavailable || passed}
                disabled={unavailable}
                className={["dac-slider-captcha__handle", classNames.handle].filter(Boolean).join(" ")}
                style={{
                    background: token.colorBgContainer,
                    color: token.colorText,
                    insetInlineStart: `calc((100% - ${handleWidth}px) * ${progress})`,
                    ...styles.handle,
                }}
                onPointerDown={(event) => {
                    if (unavailable || current.current.passed || !event.isPrimary || event.button !== 0 || drag.current)
                        return;
                    const width = (root.current?.clientWidth ?? 0) - event.currentTarget.offsetWidth;
                    if (width <= 0) return;
                    event.preventDefault();
                    event.currentTarget.focus();
                    event.currentTarget.setPointerCapture(event.pointerId);
                    drag.current = {
                        pointer: event.pointerId,
                        x: event.clientX,
                        width,
                        rtl: getComputedStyle(event.currentTarget).direction === "rtl",
                    };
                    started.current = performance.now();
                    update({ moving: true });
                }}
                onPointerMove={move}
                onPointerUp={(event) => {
                    move(event);
                    if (drag.current?.pointer === event.pointerId) cancel();
                }}
                onPointerCancel={cancel}
                onLostPointerCapture={() => {
                    if (drag.current) cancel();
                }}
                onBlur={() => {
                    cancel();
                }}
                onKeyDown={(event) => {
                    if (unavailable || current.current.passed) return;
                    const rtl = getComputedStyle(event.currentTarget).direction === "rtl";
                    const forward = rtl ? "ArrowLeft" : "ArrowRight";
                    const backward = rtl ? "ArrowRight" : "ArrowLeft";
                    if (![forward, backward, "ArrowUp", "ArrowDown", "Home", "End", "Escape"].includes(event.key))
                        return;
                    event.preventDefault();
                    if (event.key === "Escape" || event.key === "Home") {
                        cancel();
                        return;
                    }
                    started.current ??= performance.now();
                    const next =
                        event.key === "End"
                            ? 1
                            : Math.max(
                                  0,
                                  Math.min(
                                      1,
                                      Math.round(
                                          current.current.progress * 10 +
                                              ([forward, "ArrowUp"].includes(event.key) ? 1 : -1)
                                      ) / 10
                                  )
                              );
                    update({ progress: next });
                    if (next >= 1) complete();
                }}
            >
                {passed
                    ? renderDashSlot(successIcon ?? <CheckOutlined />)
                    : renderDashSlot(
                          icon ?? (
                              <DoubleRightOutlined
                                  style={{ transform: direction === "rtl" ? "rotate(180deg)" : undefined }}
                              />
                          )
                      )}
            </button>
        </div>
    );
};

export default SliderCaptcha;
