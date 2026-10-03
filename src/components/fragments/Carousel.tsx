import React, { useEffect, useRef } from "react";
import AntdCarousel from "antd/es/carousel";
import type { CarouselRef } from "antd/es/carousel";
import { CarouselProps } from "props/dataDisplay/Carousel";
import { renderDashSlot, renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Carousel */
const Carousel = (props: CarouselProps) => {
    const { children, loading_state, setProps, slickGoTo } = props;
    const componentPath = getContextPath();
    const ref = useRef<CarouselRef>(null);
    useEffect(() => {
        if (typeof slickGoTo === "number") ref.current?.goTo(slickGoTo, true);
    }, [slickGoTo]);
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    delete resolved.current;
    resolved.nextArrow = renderDashSlotAtPath(resolved.nextArrow as React.ReactNode, [
        ...componentPath,
        "props",
        "nextArrow",
    ]);
    resolved.prevArrow = renderDashSlotAtPath(resolved.prevArrow as React.ReactNode, [
        ...componentPath,
        "props",
        "prevArrow",
    ]);
    const slides = React.Children.toArray(renderDashSlot(children)).map((slide, index) => (
        <div key={index} data-dac-carousel-slide>
            {slide}
        </div>
    ));
    return (
        <AntdCarousel
            ref={ref}
            {...(resolved as React.ComponentProps<typeof AntdCarousel>)}
            beforeChange={(previous) => setProps?.({ previous })}
            afterChange={(current) => setProps?.({ current })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {slides}
        </AntdCarousel>
    );
};

export default Carousel;
