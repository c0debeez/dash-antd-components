import React, { useContext, useEffect, useRef, useState } from "react";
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
    const { componentDisabled } = ConfigProvider.useConfig();
    const { token } = antdTheme.useToken();
    const root = useRef<HTMLDivElement>(null);
    const publish = useRef(setProps);
    publish.current = setProps;
    const handle = useRef<HTMLButtonElement>(null);
    const drag = useRef<{ pointer: number; x: number; width: number; rtl: boolean } | null>(null);
    const started = useRef<number | null>(null);
    const passed = useRef(value);
    const count = useRef(n_success);
    count.current = Math.max(count.current, n_success);
    const [progress, setProgress] = useState(value ? 1 : 0);
    const [moving, setMoving] = useState(false);
    const [handleWidth, setHandleWidth] = useState(40);
    const direction = dir || config.direction || "ltr";
    const isDisabled = disabled ?? componentDisabled ?? false;
    const english = config.locale?.locale?.startsWith("en");
    const hint = text ?? (english ? "Hold and drag to the end" : "按住滑块，拖动到末端");
    const success = successText ?? (english ? "Verified" : "验证通过");

    const cancel = () => {
        const pointer = drag.current?.pointer;
        drag.current = null;
        if (pointer !== undefined && handle.current?.hasPointerCapture(pointer))
            handle.current.releasePointerCapture(pointer);
        started.current = null;
        setMoving(false);
        setProgress(passed.current ? 1 : 0);
    };
    useEffect(() => {
        passed.current = value;
        cancel();
        publish.current?.({ value });
        // Reset only when the controlled value or interaction constraints change.
    }, [value, isDisabled, direction]);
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
        });
        if (root.current) observer.observe(root.current);
        if (handle.current) observer.observe(handle.current);
        return () => observer.disconnect();
    }, []);

    const complete = () => {
        if (passed.current || isDisabled) return;
        passed.current = true;
        const elapsed = Math.max(0, Math.round(performance.now() - (started.current ?? performance.now())));
        cancel();
        count.current += 1;
        onChange?.(true);
        setProps?.({ value: true, duration: elapsed, n_success: count.current });
    };
    const move = (event: React.PointerEvent<HTMLButtonElement>) => {
        const current = drag.current;
        if (!current || current.pointer !== event.pointerId) return;
        const distance = (event.clientX - current.x) * (current.rtl ? -1 : 1);
        const next = Math.min(1, Math.max(0, distance / current.width));
        setProgress(next);
        if (next >= 1) complete();
    };
    const color = passed.current ? token.colorTextLightSolid : token.colorTextSecondary;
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
                    "--dac-captcha-text": token.colorTextSecondary,
                    "--dac-captcha-shine": token.colorTextLightSolid,
                    ...style,
                    ...styles.root,
                } as React.CSSProperties
            }
            aria-disabled={isDisabled}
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
                style={styles.text}
                aria-live="polite"
            >
                <span className={passed.current ? undefined : "dac-slider-captcha__hint"}>
                    {passed.current ? success : hint}
                </span>
            </div>
            <button
                ref={handle}
                type="button"
                role="slider"
                aria-label={passed.current ? success : hint}
                aria-valuemin={0}
                aria-valuemax={100}
                aria-valuenow={Math.round(progress * 100)}
                aria-valuetext={passed.current ? success : `${Math.round(progress * 100)}%`}
                aria-disabled={isDisabled || passed.current}
                disabled={isDisabled}
                className={["dac-slider-captcha__handle", classNames.handle].filter(Boolean).join(" ")}
                style={{
                    background: token.colorBgContainer,
                    color: token.colorText,
                    insetInlineStart: `calc((100% - ${handleWidth}px) * ${progress})`,
                    ...styles.handle,
                }}
                onPointerDown={(event) => {
                    if (isDisabled || passed.current || !event.isPrimary || event.button !== 0 || drag.current) return;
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
                    setMoving(true);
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
                    if (!drag.current && !passed.current) cancel();
                }}
                onKeyDown={(event) => {
                    if (isDisabled || passed.current) return;
                    const rtl = getComputedStyle(event.currentTarget).direction === "rtl";
                    const forward = rtl ? "ArrowLeft" : "ArrowRight";
                    const backward = rtl ? "ArrowRight" : "ArrowLeft";
                    if (![forward, backward, "Home", "End", "Escape"].includes(event.key)) return;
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
                                  Math.min(1, Math.round(progress * 10 + (event.key === forward ? 1 : -1)) / 10)
                              );
                    setProgress(next);
                    if (next >= 1) complete();
                }}
            >
                {passed.current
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
