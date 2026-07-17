import React from "react";
import { IconProps } from "props/icon";

const LazyIcon = React.lazy(() => import(/* webpackChunkName: "async-icon" */ "../../fragments/Icon"));

/** Icon */
const Icon = (props: IconProps) => {
    return (
        <React.Suspense
            fallback={
                <span
                    aria-hidden
                    data-dac-async-placeholder="Icon"
                    style={{ display: "inline-block", width: "1em", height: "1em", verticalAlign: "-0.125em" }}
                />
            }
        >
            <LazyIcon {...props} />
        </React.Suspense>
    );
};

export default Icon;
