import type { MotionFrame, MotionPreset } from "props/extensions/Motion";

export function frame(value: MotionFrame = {}) {
    const { x = 0, y = 0, rotate = 0, scale = 1, opacity = 1, blur = 0 } = value;
    return {
        opacity: String(opacity),
        transform:
            x || y || rotate || scale !== 1 ? `translate(${x}px,${y}px) rotate(${rotate}deg) scale(${scale})` : "none",
        filter: blur ? `blur(${blur}px)` : "none",
    };
}

const presets: Record<MotionPreset, MotionFrame> = {
    fade: { opacity: 0 },
    fadeUp: { y: 16, opacity: 0 },
    fadeDown: { y: -16, opacity: 0 },
    fadeLeft: { x: 16, opacity: 0 },
    fadeRight: { x: -16, opacity: 0 },
    slideUp: { y: 32 },
    slideDown: { y: -32 },
    slideLeft: { x: 32 },
    slideRight: { x: -32 },
    zoomIn: { scale: 0.5, opacity: 0 },
    zoomOut: { scale: 1.3, opacity: 0 },
    scale: { scale: 0.92, opacity: 0 },
    blur: { blur: 8, opacity: 0 },
    flipX: { opacity: 0 },
    flipY: { opacity: 0 },
    collapse: {},
    collapseWidth: {},
    none: {},
};

export function boundary(spec: MotionPreset | MotionFrame) {
    if (typeof spec !== "string") return frame(spec);
    if (!Object.prototype.hasOwnProperty.call(presets, spec)) throw new Error("Invalid motion preset: " + spec);
    const result: Keyframe = frame(presets[spec]);
    if (spec === "flipX" || spec === "flipY")
        result.transform = "perspective(800px) rotate" + spec.slice(-1) + "(90deg)";
    if (spec === "collapse" || spec === "collapseWidth") {
        const dim = spec === "collapse" ? "height" : "width";
        result[dim] = "0px";
        result.overflow = "clip";
    }
    return result;
}

export function expanded(spec: MotionPreset | MotionFrame, element: HTMLElement, target: MotionFrame = {}) {
    const result: Keyframe = frame(target);
    if (spec === "collapse" || spec === "collapseWidth") {
        const dim = spec === "collapse" ? "height" : "width";
        result[dim] = (dim === "height" ? element.scrollHeight : element.scrollWidth) + "px";
        result.overflow = "clip";
    }
    return result;
}
