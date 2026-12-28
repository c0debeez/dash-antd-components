import isEqual from "lodash/isEqual";
import { useState } from "react";

/** Return a stable revision number that changes only when a value changes deeply. */
export const useDeepCompareSignal = (value: unknown) => {
    // Keep the snapshot in React state so abandoned renders cannot advance the committed revision.
    const [snapshot, setSnapshot] = useState({ value, revision: 0 });
    if (!isEqual(snapshot.value, value)) {
        const revision = snapshot.revision + 1;
        setSnapshot({ value, revision });
        return revision;
    }
    return snapshot.revision;
};
