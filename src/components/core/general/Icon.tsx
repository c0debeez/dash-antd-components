import React from "react";
import { IconProps } from "props/icon";

const OutlinedIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-outlined" */ "../../fragments/icons/IconOutlined")
);
const FilledIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-filled" */ "../../fragments/icons/IconFilled")
);
const TwoToneIcon = React.lazy(
    () => import(/* webpackChunkName: "async-icon-twotone" */ "../../fragments/icons/IconTwoTone")
);

const placeholder = (
    <span
        aria-hidden
        data-dac-async-placeholder="Icon"
        style={{ display: "inline-block", width: "1em", height: "1em", verticalAlign: "-0.125em" }}
    />
);

/** Icon */
const Icon = (props: IconProps) => {
    const LazyIcon = props.icon.endsWith("TwoTone")
        ? TwoToneIcon
        : props.icon.endsWith("Filled")
          ? FilledIcon
          : OutlinedIcon;
    return (
        <React.Suspense fallback={placeholder}>
            <LazyIcon {...props} />
        </React.Suspense>
    );
};

export default Icon;
