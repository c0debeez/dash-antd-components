import React, { useMemo } from "react";
import AntdTour from "antd/es/tour";
import { TourProps } from "props/dataDisplay";
import { normalizeItemSlots, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Tour */
const Tour = (props: TourProps) => {
    const {
        closeIcon,
        current,
        loading_state,
        n_changes,
        n_closes,
        n_finishes,
        n_open_changes,
        open,
        setProps,
        steps,
    } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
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
            onChange={(nextCurrent) => setProps?.({ current: nextCurrent, n_changes: (n_changes || 0) + 1 })}
            onClose={() =>
                setProps?.({ open: false, n_closes: (n_closes || 0) + 1, n_open_changes: (n_open_changes || 0) + 1 })
            }
            onFinish={() =>
                setProps?.({
                    open: false,
                    n_finishes: (n_finishes || 0) + 1,
                    n_open_changes: (n_open_changes || 0) + 1,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Tour;
