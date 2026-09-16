import { useRef } from "react";
import type { RefObject } from "react";
import { Scene } from "@antv/l7-scene";
import type { BaseLayer } from "@antv/l7-layers";
import type { Marker, MarkerLayer } from "@antv/l7-component";
import type { L7Layer, L7Marker, L7Props } from "props/extensions/L7";

export interface LayerEntry {
    layer: BaseLayer;
    spec: L7Layer;
    appearance: string;
}

export interface MarkerEntry {
    marker: Marker;
    spec: L7Marker;
}

export interface L7Callbacks {
    setProps: L7Props["setProps"];
    clear_on_unhover: boolean;
    markers: L7Marker[];
}

export interface L7Runtime {
    root: RefObject<HTMLDivElement | null>;
    scene: RefObject<Scene | null>;
    layers: RefObject<Map<string, LayerEntry>>;
    markers: RefObject<Map<string, MarkerEntry>>;
    markerLayer: RefObject<MarkerLayer | null>;
    callbacks: RefObject<L7Callbacks>;
    version: RefObject<number>;
    pending: RefObject<Promise<void>>;
    registeredImages: RefObject<Record<string, string>>;
}

export function useRuntime(setProps: L7Props["setProps"], clear_on_unhover: boolean, markers: L7Marker[]): L7Runtime {
    const runtime: L7Runtime = {
        root: useRef<HTMLDivElement>(null),
        scene: useRef<Scene | null>(null),
        layers: useRef(new Map<string, LayerEntry>()),
        markers: useRef(new Map<string, MarkerEntry>()),
        markerLayer: useRef<MarkerLayer | null>(null),
        callbacks: useRef({ setProps, clear_on_unhover, markers }),
        version: useRef(0),
        pending: useRef(Promise.resolve()),
        registeredImages: useRef<Record<string, string>>({}),
    };
    runtime.callbacks.current = { setProps, clear_on_unhover, markers };
    return runtime;
}
