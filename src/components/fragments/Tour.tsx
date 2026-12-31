import React, { useMemo } from "react";
import AntdTour from "antd/es/tour";
import { TourProps } from "props/dataDisplay/Tour";
import { normalizeItemSlots, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Tour */
const Tour = (props: TourProps) => {
    const { closeIcon, current, loading_state, n_close, n_finish, open, setProps, steps } = props;
    const componentPath = getContextPath();
    const pendingClose = React.useRef(false);
    React.useEffect(
        () => () => {
            pendingClose.current = false;
        },
        []
    );
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.n_close;
    delete resolved.n_finish;
    const normalizedSteps = useMemo(() => {
        const functionSteps = resolveProp(steps, { props });
        const rendered = normalizeItemSlots(
            functionSteps,
            ["title", "description", "cover", "closeIcon"],
            [...componentPath, "props", "steps"]
        );
        if (!Array.isArray(rendered)) return rendered;
        return rendered.map((step) => {
            if (!step || typeof step !== "object") return step;
            const item = step as Record<string, unknown>;
            if (typeof item.target === "string") {
                const selector = item.target;
                return { ...item, target: () => document.querySelector(selector) as HTMLElement | null };
            }
            return item;
        });
    }, [componentPath, props, steps]);
    return (
        <AntdTour
            {...(resolved as React.ComponentProps<typeof AntdTour>)}
            closeIcon={renderDashSlot(closeIcon)}
            current={current}
            open={open}
            steps={normalizedSteps as React.ComponentProps<typeof AntdTour>["steps"]}
            onChange={(nextCurrent) => setProps?.({ current: nextCurrent })}
            onClose={() => {
                // rc-tour calls onClose synchronously before onFinish on the last step.
                pendingClose.current = true;
                queueMicrotask(() => {
                    if (!pendingClose.current) return;
                    pendingClose.current = false;
                    setProps?.({ open: false, n_close: (n_close || 0) + 1 });
                });
            }}
            onFinish={() => {
                pendingClose.current = false;
                setProps?.({
                    open: false,
                    n_finish: (n_finish || 0) + 1,
                });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Tour;
