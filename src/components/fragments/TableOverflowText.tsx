import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdTooltip from "antd/es/tooltip";
import type { TooltipProps } from "antd/es/tooltip";

const TableOverflowText = ({ children, tooltip }: { children: React.ReactNode; tooltip: TooltipProps }) => {
    const textRef = useRef<HTMLSpanElement>(null);
    const [requested, setRequested] = useState(false);
    const [text, setText] = useState("");
    const measure = useCallback(() => {
        const node = textRef.current;
        setText(node && node.scrollWidth > node.clientWidth ? (node.textContent?.trim() ?? "") : "");
    }, []);

    useEffect(() => {
        if (!requested || !textRef.current) return;
        measure();
        if (typeof ResizeObserver === "undefined") return;
        const observer = new ResizeObserver(measure);
        observer.observe(textRef.current);
        return () => observer.disconnect();
    }, [requested, children, measure]);

    return (
        <AntdTooltip
            trigger={["hover", "focus"]}
            {...tooltip}
            open={requested && !!text}
            title={() => text}
            onOpenChange={(open) => {
                if (open) measure();
                setRequested(open);
            }}
        >
            <span
                ref={textRef}
                tabIndex={typeof children === "string" || typeof children === "number" ? 0 : undefined}
                onMouseLeave={() => {
                    if (!text && !textRef.current?.contains(document.activeElement)) setRequested(false);
                }}
                onBlur={(event) => {
                    if (!text && !event.currentTarget.matches(":hover")) setRequested(false);
                }}
                style={{
                    display: "block",
                    maxWidth: "100%",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                    whiteSpace: "nowrap",
                }}
            >
                {children}
            </span>
        </AntdTooltip>
    );
};

export default TableOverflowText;
