import React from "react";
import { LottieProps } from "props/extensions/Lottie";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyLottie = React.lazy(
    () => import(/* webpackChunkName: "async-lottie" */ "../fragments/async/extensions/Lottie")
);

/** Lightweight SVG animation player with Dash playback controls. Expressions and advanced effects are not supported. */
const Lottie = (props: LottieProps) => (
    <AsyncBoundary
        componentName="Lottie"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyLottie {...props} />
    </AsyncBoundary>
);

export default Lottie;
