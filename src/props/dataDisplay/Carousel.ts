import React from "react";
import { ChildrenProps, FunctionProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CarouselProps extends DataDisplayBaseProps, ChildrenProps {
    /** Enable keyboard navigation between slides */
    accessibility?: boolean;
    /** Adjust the slide's height automatically */
    adaptiveHeight?: boolean;
    /** Named function used to append carousel dots. */
    appendDots?: FunctionProps;
    /** Whether to show switch arrows */
    arrows?: boolean;
    /** Whether to scroll automatically, you can specify autoplay={{ dotDuration: true }} to display the progress bar */
    autoplay?: boolean | { dotDuration?: boolean };
    /** Delay between each auto scroll (in milliseconds) */
    autoplaySpeed?: number;
    /** Center the active slide and show parts of adjacent slides */
    centerMode?: boolean;
    /** Padding around the centered slide */
    centerPadding?: string;
    /** CSS timing function for slide transitions */
    cssEase?: string;
    /** Named function used to render paging controls. */
    customPaging?: FunctionProps;
    /** The position of the dots, which can be one of top bottom start end */
    dotPlacement?: "top" | "bottom" | "start" | "end";
    /** Whether to show the dots at the bottom of the gallery, object for dotsClass */
    dots?: boolean | { className?: string };
    /** Enable scrollable via dragging on desktop */
    draggable?: boolean;
    /** Transition interpolation function name */
    easing?: string;
    /** Resistance when swiping beyond the first or last slide */
    edgeFriction?: number;
    /** Transition effect */
    effect?: "scrollx" | "fade";
    /** Whether to use fade transition */
    fade?: boolean;
    /** Select a slide when it is clicked */
    focusOnSelect?: boolean;
    /** Infinitely wrap around contents */
    infinite?: boolean;
    /** Zero-based index of the initially displayed slide */
    initialSlide?: number;
    /** Slide loading strategy: ondemand, progressive or anticipated */
    lazyLoad?: "ondemand" | "progressive" | "anticipated";
    /** Custom next arrow node. */
    nextArrow?: React.ReactNode;
    /** Pause autoplay while hovering over the navigation dots */
    pauseOnDotsHover?: boolean;
    /** Pause autoplay when a slide receives focus */
    pauseOnFocus?: boolean;
    /** Pause autoplay while hovering over the carousel */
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
    /** Number of slides advanced per navigation action */
    slidesToScroll?: number;
    /** Number of slides visible at once */
    slidesToShow?: number;
    /** Animation speed in milliseconds */
    speed?: number;
    /** Slide index forwarded to Ant Design slickGoTo. */
    slickGoTo?: number;
    /** Allow swiping between slides */
    swipe?: boolean;
    /** Allow a swipe to advance directly to the nearest slide */
    swipeToSlide?: boolean;
    /** Allow touch gestures to move slides */
    touchMove?: boolean;
    /** Touch swipe threshold. */
    touchThreshold?: number;
    /** Use CSS transitions for slide animation */
    useCSS?: boolean;
    /** Whether to use CSS transforms. */
    useTransform?: boolean;
    /** Whether slides use variable widths. */
    variableWidth?: boolean;
    /** Arrange slides vertically */
    vertical?: boolean;
    /** Whether vertical swiping is enabled. */
    verticalSwiping?: boolean;
    /** Whether to wait for the animation when switching */
    waitForAnimate?: boolean;
    /** Current slide index reported to Dash. */
    current?: number;
    /** Previous slide index reported after a change */
    previous?: number;
}
