import React, { useEffect, useLayoutEffect, useRef, useState } from "react";
import Grid from "antd/es/grid";
import theme from "antd/es/theme";
import type { MarqueeProps } from "props/utilities/Marquee";
import { getLoadingState, stringifyId } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import { useResizeObserver } from "utils/useResizeObserver";
import "./Marquee.css";

const breakpoints = ["xxxl", "xxl", "xl", "lg", "md", "sm", "xs"] as const;
type Steps<T> = Partial<Record<(typeof breakpoints)[number], T>>;
function responsive<T extends boolean | string | number>(
    value: T | Steps<T> | undefined,
    screens: Steps<boolean>,
    fallback: T
): T {
    if (value == null) return fallback;
    if (typeof value !== "object") return value;
    for (const key of breakpoints) if ((screens[key] || key === "xs") && value[key] != null) return value[key]!;
    return fallback;
}

function fadeMask(props: MarqueeProps, vertical: boolean) {
    const { fadeEdges, fadeEdgesSize = "10%" } = props;
    if (!fadeEdges) return;
    const [x = "10%", y = x] = Array.isArray(fadeEdgesSize) ? fadeEdgesSize : [fadeEdgesSize];
    const length = (s: number | string) => (typeof s === "number" ? Math.max(0, s) + "px" : s);
    const linear = (axis: string, size: string) =>
        "linear-gradient(to " + axis + ",transparent,#000 " + size + ",#000 calc(100% - " + size + "),transparent)";
    const h = linear("right", length(x)),
        v = linear("bottom", length(y));
    if (fadeEdges === "ellipse")
        return "radial-gradient(ellipse closest-side,#000 calc(100% - " + length(x) + "),transparent)";
    return fadeEdges === "rect" ? h + "," + v : vertical ? v : h;
}

// Only the first group belongs to React and Dash. Copies must not participate in focus,
// form submission, ID lookup or resource playback.
function visualCopy(group: HTMLElement) {
    const copy = group.cloneNode(true) as HTMLElement;
    copy.setAttribute("aria-hidden", "true");
    copy.inert = true;
    copy.querySelectorAll("script,style,link,iframe,object,embed,video,audio,source").forEach((el) => el.remove());
    for (const node of [copy, ...copy.querySelectorAll("*")]) {
        for (const key of node.getAttributeNames()) {
            if (
                /^(id|name|for|form|autofocus|tabindex|aria-labelledby|aria-describedby|aria-controls|aria-owns|list|on.*)$/i.test(
                    key
                )
            )
                node.removeAttribute(key);
        }
    }
    return copy;
}
function useHiddenPause(root: React.RefObject<HTMLDivElement | null>, enabled: boolean) {
    const [hidden, setHidden] = useState(false);
    useEffect(() => {
        if (!enabled) return;
        let outside = false;
        const update = () => setHidden(outside || document.hidden);
        const observer =
            typeof IntersectionObserver === "undefined"
                ? null
                : new IntersectionObserver(([entry]) => {
                      outside = !entry.isIntersecting;
                      update();
                  });
        if (root.current) observer?.observe(root.current);
        document.addEventListener("visibilitychange", update);
        update();
        return () => {
            observer?.disconnect();
            document.removeEventListener("visibilitychange", update);
        };
    }, [enabled, root]);
    return enabled && hidden;
}

export default function Marquee(props: MarqueeProps) {
    const {
        id,
        children,
        variant = "default",
        duration = 20,
        repeat = 2,
        autoFill = true,
        pauseOnHidden = true,
        pauseOnFocus = true,
        respectReducedMotion = true,
        fadeEdgeColor,
        radius = 180,
    } = props;
    const { token } = theme.useToken();
    const screens = Grid.useBreakpoint();
    const circle = variant === "circle";
    const vertical = !circle && responsive<boolean>(props.vertical, screens, false);
    const gap = responsive<number | string>(props.gap, screens, "middle");
    const spacing =
        gap === "small" ? token.marginSM : gap === "middle" ? token.margin : gap === "large" ? token.marginLG : gap;
    const root = useRef<HTMLDivElement>(null),
        group = useRef<HTMLDivElement>(null),
        copies = useRef<HTMLDivElement>(null);
    const [focus, setFocus] = useState(false);
    const [reduced, setReduced] = useState(false);
    useEffect(() => {
        const query = window.matchMedia("(prefers-reduced-motion: reduce)");
        const sync = () => setReduced(query.matches);
        sync();
        query.addEventListener("change", sync);
        return () => query.removeEventListener("change", sync);
    }, []);
    const still = !token.motion || (respectReducedMotion && reduced) || (pauseOnFocus && focus) || duration <= 0;
    const hiddenPause = useHiddenPause(root, pauseOnHidden);
    const [count, setCount] = useState(1);
    const moving = !still && !circle;
    const measure = () => {
        const el = root.current,
            src = group.current;
        if (!el || !src || !moving) return;
        const extent = vertical ? el.clientHeight : el.clientWidth;
        const size = vertical ? src.offsetHeight : src.offsetWidth;
        if (!extent || !size || !src.childElementCount) {
            setCount(1);
            return;
        }
        const fill = autoFill ? Math.ceil(extent / size) + 1 : 2;
        setCount(Math.min(64, Math.max(2, Math.floor(repeat), fill)));
    };
    useResizeObserver(() => root.current, measure, [repeat, autoFill, vertical], moving);
    useResizeObserver(() => group.current, measure, [vertical], moving);
    useLayoutEffect(() => {
        const src = group.current,
            target = copies.current;
        if (!src || !target || !moving || count <= 1) return;
        let frame = 0;
        const refresh = () => {
            frame = 0;
            const copy = visualCopy(src);
            const fragment = document.createDocumentFragment();
            for (let i = 1; i < count; i++) fragment.append(i === 1 ? copy : copy.cloneNode(true));
            target.replaceChildren(fragment);
        };
        refresh();
        const observer = new MutationObserver(() => {
            if (!frame) frame = requestAnimationFrame(refresh);
        });
        observer.observe(src, { childList: true, subtree: true, characterData: true, attributes: true });
        return () => {
            observer.disconnect();
            cancelAnimationFrame(frame);
            target.replaceChildren();
        };
    }, [count, moving]);
    useLayoutEffect(() => {
        if (still && focus && root.current?.contains(document.activeElement)) {
            document.activeElement?.scrollIntoView({ block: "nearest", inline: "nearest" });
        }
        if (!still && root.current) {
            root.current.scrollLeft = 0;
            root.current.scrollTop = 0;
        }
    }, [still, focus]);

    const styles = resolveProp(props.styles, { props }) as MarqueeProps["styles"];
    const classes = resolveProp(props.classNames, { props }) as MarqueeProps["classNames"];
    const slot = (name: keyof NonNullable<MarqueeProps["styles"]>) => ({
        className: ["dac-marquee-" + name, classes?.[name], name === "root" && props.className]
            .filter(Boolean)
            .join(" "),
        style: styles?.[name] as React.CSSProperties,
    });
    const items = React.Children.toArray(children);
    const [rx = 180, rz = rx] = Array.isArray(radius) ? radius : [radius];
    const mask = still ? undefined : fadeMask(props, vertical);
    const ring = circle && !still;
    const tilt = props.tilt ?? (circle ? 15 : 45);
    const maskStyle: React.CSSProperties = { maskImage: mask, maskComposite: "intersect" };
    const attributes = Object.fromEntries(Object.entries(props).filter(([key]) => /^(data|aria)-/.test(key)));
    return (
        <div
            {...attributes}
            ref={root}
            {...slot("root")}
            id={id == null ? undefined : stringifyId(id)}
            role={props.role}
            tabIndex={props.tabIndex}
            lang={props.lang}
            hidden={props.hidden}
            dir={props.dir}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
            data-variant={still ? "static" : variant}
            data-vertical={vertical}
            data-hover={!!props.pauseOnHover}
            data-paused={!!props.paused || hiddenPause}
            onFocus={(event) => {
                if (event.target.matches(":focus-visible")) setFocus(true);
            }}
            onBlur={(event) => {
                if (!event.currentTarget.contains(event.relatedTarget)) setFocus(false);
            }}
            style={
                {
                    fontFamily: token.fontFamily,
                    color: token.colorText,
                    fontSize: token.fontSize,
                    height: vertical || circle ? 240 : undefined,
                    "--mq-gap": typeof spacing === "number" ? spacing + "px" : spacing,
                    "--mq-duration": duration + "s",
                    "--mq-direction": props.reverse ? "reverse" : "normal",
                    "--mq-counter": props.reverse ? "normal" : "reverse",
                    "--mq-step": -100 / count + "%",
                    "--mq-depth": Math.max(1, props.perspective ?? 1000) + "px",
                    "--mq-tilt": tilt + "deg",
                    "--mq-rotate": (props.rotate ?? 0) + "deg",
                    "--mq-skew": (props.skew ?? 0) + "deg",
                    "--mq-radius": Math.max(0, rx) + "px",
                    "--mq-scale": rx > 0 ? rz / rx : 1,
                    ...styles?.root,
                    ...props.style,
                } as React.CSSProperties
            }
        >
            <div className="dac-marquee-window" style={!fadeEdgeColor ? maskStyle : undefined}>
                <div className="dac-marquee-plane">
                    <div
                        {...slot("content")}
                        style={{
                            animationName:
                                still || (!circle && count === 1)
                                    ? "none"
                                    : circle
                                      ? "dac-marquee-spin"
                                      : vertical
                                        ? "dac-marquee-y"
                                        : "dac-marquee-x",
                            ...styles?.content,
                        }}
                    >
                        <div ref={group} {...slot("group")}>
                            {items.map((child, i) => (
                                <div
                                    key={React.isValidElement(child) ? child.key : i}
                                    {...slot("item")}
                                    style={{
                                        ...(ring
                                            ? {
                                                  transform:
                                                      "translate(-50%, -50%) rotateY(" +
                                                      (360 * i) / items.length +
                                                      "deg) translateZ(var(--mq-radius)) rotateY(" +
                                                      (-360 * i) / items.length +
                                                      "deg)",
                                              }
                                            : {}),
                                        ...styles?.item,
                                    }}
                                >
                                    {circle ? <div className="dac-marquee-face">{child}</div> : child}
                                </div>
                            ))}
                        </div>
                        {moving && <div className="dac-marquee-copies" ref={copies} aria-hidden="true" />}
                    </div>
                </div>
            </div>
            {mask && fadeEdgeColor && (
                <div
                    {...slot("fade")}
                    style={{
                        background: fadeEdgeColor,
                        maskImage: "linear-gradient(black,black)," + mask,
                        maskComposite: "subtract, intersect",
                        ...styles?.fade,
                    }}
                />
            )}
        </div>
    );
}
