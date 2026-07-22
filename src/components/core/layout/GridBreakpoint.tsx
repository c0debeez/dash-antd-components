import { useEffect, useMemo, useRef } from "react";
import useBreakpoint from "antd/es/grid/hooks/useBreakpoint";
import { GridBreakpointProps } from "props/compound";


/** Exposes Grid.useBreakpoint as Dash state. */
const GridBreakpoint = (props: GridBreakpointProps) => {
    const screens = useBreakpoint(props.refreshOnChange);
    const serialized = JSON.stringify(screens);
    const previous = useRef("");
    const activeBreakpoints = useMemo(
        () =>
            Object.entries(screens)
                .filter(([, active]) => active)
                .map(([breakpoint]) => breakpoint),
        [screens]
    );
    useEffect(() => {
        if (serialized !== previous.current) {
            previous.current = serialized;
            props.setProps?.({ screens, activeBreakpoints, n_changes: (props.n_changes || 0) + 1 });
        }
    }, [activeBreakpoints, props, screens, serialized]);
    return null;
};

export default GridBreakpoint;
