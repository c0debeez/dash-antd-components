import React from "react";
import { IconProps } from "props/icon";

const LazyIcon = React.lazy(() => import(/* webpackChunkName: "icon" */ "../../fragments/Icon"));

/** Icon component */
const Icon = (props: IconProps) => {
    return (
        <React.Suspense fallback={null}>
            <LazyIcon {...props} />
        </React.Suspense>
    );
};

export default Icon;
