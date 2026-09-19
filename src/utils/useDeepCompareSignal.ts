import isEqual from "lodash/isEqual";
import { useRef } from "react";

/** Return a stable revision number that changes only when a value changes deeply. */
export const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};
