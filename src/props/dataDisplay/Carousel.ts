import React from "react";
import { FunctionProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CarouselProps extends DataDisplayBaseProps {
    /** Ant Design accessibility configuration. */
    accessibility?: boolean;
    /** Ant Design adaptiveHeight configuration. */
    adaptiveHeight?: boolean;
    /** Named function used to append carousel dots. */
    appendDots?: FunctionProps;
    /** Ant Design arrows configuration. */
    arrows?: boolean;
    /** Ant Design autoplay configuration. */
    autoplay?: boolean | { dotDuration?: boolean };
    /** Ant Design autoplaySpeed configuration. */
    autoplaySpeed?: number;
    /** Ant Design centerMode configuration. */
    centerMode?: boolean;
    /** Ant Design centerPadding configuration. */
    centerPadding?: string;
    /** Ant Design cssEase configuration. */
    cssEase?: string;
    /** Named function used to render paging controls. */
    customPaging?: FunctionProps;
    /** Ant Design dotPlacement configuration. */
    dotPlacement?: "top" | "bottom" | "start" | "end";
    /** Ant Design dots configuration. */
    dots?: boolean | { className?: string };
    /** Ant Design draggable configuration. */
    draggable?: boolean;
    /** Ant Design easing configuration. */
    easing?: string;
    /** Ant Design edgeFriction configuration. */
    edgeFriction?: number;
    /** Ant Design effect configuration. */
    effect?: "scrollx" | "fade";
    /** Ant Design fade configuration. */
    fade?: boolean;
    /** Ant Design focusOnSelect configuration. */
    focusOnSelect?: boolean;
    /** Ant Design infinite configuration. */
    infinite?: boolean;
    /** Ant Design initialSlide configuration. */
    initialSlide?: number;
    /** Ant Design lazyLoad configuration. */
    lazyLoad?: "ondemand" | "progressive" | "anticipated";
    /** Custom next arrow node. */
    nextArrow?: React.ReactNode;
    /** Ant Design pauseOnDotsHover configuration. */
    pauseOnDotsHover?: boolean;
    /** Ant Design pauseOnFocus configuration. */
    pauseOnFocus?: boolean;
    /** Ant Design pauseOnHover configuration. */
    pauseOnHover?: boolean;
    /** Custom previous arrow node. */
    prevArrow?: React.ReactNode;
    /** Responsive slick settings. */
    responsive?: Array<Record<string, JSONValue>>;
    /** Number of slide rows. */
    rows?: number;
    /** Whether layout direction is right-to-left. */
    rtl?: boolean;
    /** Slide element name. */
    slide?: string;
    /** Slides per row. */
    slidesPerRow?: number;
    /** Ant Design slidesToScroll configuration. */
    slidesToScroll?: number;
    /** Ant Design slidesToShow configuration. */
    slidesToShow?: number;
    /** Ant Design speed configuration. */
    speed?: number;
    /** Slide index forwarded to Ant Design slickGoTo. */
    slickGoTo?: number;
    /** Ant Design swipe configuration. */
    swipe?: boolean;
    /** Ant Design swipeToSlide configuration. */
    swipeToSlide?: boolean;
    /** Ant Design touchMove configuration. */
    touchMove?: boolean;
    /** Touch swipe threshold. */
    touchThreshold?: number;
    /** Ant Design useCSS configuration. */
    useCSS?: boolean;
    /** Whether to use CSS transforms. */
    useTransform?: boolean;
    /** Whether slides use variable widths. */
    variableWidth?: boolean;
    /** Ant Design vertical configuration. */
    vertical?: boolean;
    /** Whether vertical swiping is enabled. */
    verticalSwiping?: boolean;
    /** Ant Design waitForAnimate configuration. */
    waitForAnimate?: boolean;
    /** Current slide index reported to Dash. */
    current?: number;
    /** Ant Design previous configuration. */
    previous?: number;
}
