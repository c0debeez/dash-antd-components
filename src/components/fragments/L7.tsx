import React from "react";
import { theme } from "antd";
import useLocale from "antd/es/locale/useLocale";
import type { L7Layer, L7Marker, L7Props } from "props/extensions/L7";
import { getLoadingState } from "utils/dash3";
import { omit } from "utils/object";
import { useRuntime } from "./l7/runtime";
import { useControls } from "./l7/useControls";
import { useHoverClear } from "./l7/useHoverClear";
import { useLayers } from "./l7/useLayers";
import { useMarkers } from "./l7/useMarkers";
import { usePopups } from "./l7/usePopups";
import { useResponsive } from "./l7/useResponsive";
import { useScene } from "./l7/useScene";
import { useViewState } from "./l7/useViewState";
import { EMPTY } from "./l7/utils";
import "./L7.css";

const EMPTY_LAYERS: L7Layer[] = [];
const EMPTY_MARKERS: L7Marker[] = [];
const EMPTY_POPUPS: NonNullable<L7Props["popups"]> = [];
const DEFAULT_MAP: NonNullable<L7Props["map"]> = { type: "Map" };
const DEFAULT_CONTROLS: NonNullable<L7Props["controls"]> = ["zoom", "scale", "fullscreen"];

const L7 = ({
    map = DEFAULT_MAP,
    layers = EMPTY_LAYERS,
    markers = EMPTY_MARKERS,
    markerLayer,
    popups = EMPTY_POPUPS,
    options = EMPTY,
    viewState,
    images = EMPTY,
    controls = DEFAULT_CONTROLS,
    responsive = true,
    clear_on_unhover = false,
    labels,
    id,
    style,
    className,
    loading_state,
    setProps,
    ...attributes
}: L7Props) => {
    const { token } = theme.useToken();
    const [, locale = "en_US"] = useLocale("Table");
    const zh = locale.toLowerCase().startsWith("zh");
    const text = {
        zoomIn: zh ? "放大" : "Zoom in",
        zoomOut: zh ? "缩小" : "Zoom out",
        fullscreen: zh ? "全屏" : "Fullscreen",
        exitFullscreen: zh ? "退出全屏" : "Exit fullscreen",
        geoLocate: zh ? "定位" : "Locate",
        exportImage: zh ? "导出图片" : "Export image",
        layerSwitch: zh ? "图层控制" : "Layers",
        mapTheme: zh ? "地图主题" : "Map theme",
        ...labels,
    };

    const runtime = useRuntime(setProps, clear_on_unhover, markers);
    const epoch = useScene(runtime, map, options);
    useViewState(runtime, viewState, epoch);
    const layerEpoch = useLayers(runtime, layers, images, token, locale, epoch);
    useMarkers(runtime, markers, markerLayer, epoch);
    usePopups(runtime, popups, token, locale, layerEpoch, epoch);
    useControls(runtime, controls, text, token, locale, layerEpoch, epoch);
    useResponsive(runtime, responsive, epoch);
    useHoverClear(runtime, clear_on_unhover);

    return (
        <div
            {...omit(
                [
                    "clickData",
                    "hoverData",
                    "selectedData",
                    "relayoutData",
                    "errorData",
                    "exportData",
                    "markers",
                    "viewState",
                ],
                attributes
            )}
            id={id}
            className={`dac-l7 ${className ?? ""}`}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            style={
                {
                    position: "relative",
                    minWidth: 0,
                    width: "100%",
                    height: 480,
                    fontFamily: token.fontFamily,
                    fontSize: token.fontSize,
                    color: token.colorText,
                    background: token.colorBgContainer,
                    "--dac-l7-text": token.colorText,
                    "--dac-l7-background": token.colorBgContainer,
                    "--dac-l7-border": token.colorBorder,
                    "--dac-l7-hover": token.colorFillSecondary,
                    "--dac-l7-disabled-text": token.colorTextDisabled,
                    "--dac-l7-disabled-background": token.colorBgContainerDisabled,
                    ...style,
                } as React.CSSProperties
            }
        >
            <div ref={runtime.root} style={{ width: "100%", height: "100%", position: "relative" }} />
        </div>
    );
};

export default L7;
