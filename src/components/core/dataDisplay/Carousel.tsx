import React from "react";
import { CarouselProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCarousel = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Carousel")
);

/** Carousel */
const Carousel = (props: CarouselProps) => (
    <AsyncBoundary
        componentName="Carousel"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCarousel {...props} />
    </AsyncBoundary>
);

export default Carousel;
