import React from "react";
import { CarouselProps } from "props/dataDisplay/Carousel";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCarousel = React.lazy(
    () => import(/* webpackChunkName: "async-media" */ "../../fragments/async/dataDisplay/Carousel")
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
