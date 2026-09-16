import { Map as L7LeafletMap } from "@antv/l7-leaflet";
import L7LeafletMapService from "@antv/l7-leaflet/es/lib/map";
import { tileLayer, type TileLayerOptions } from "leaflet";

/** Completes the map-service methods missing from @antv/l7-leaflet. */
class LeafletMapService extends L7LeafletMapService {
    override async init(): Promise<void> {
        const config = this.config as typeof this.config & {
            tileOptions?: TileLayerOptions;
            zoomControl?: boolean;
        };
        if (config.zoomControl === undefined) config.zoomControl = false;
        await super.init();
        const style = config.style;
        if (typeof style === "string" && /\{(?:x|y|z)\}/.test(style)) {
            tileLayer(style, {
                ...config.tileOptions,
                minZoom: config.minZoom,
                maxZoom: config.maxZoom,
            }).addTo(this.map);
        }
    }

    override getSize(): [number, number] {
        const size = this.map.getSize();
        return [size.x, size.y];
    }

    override getPitch(): number {
        return 0;
    }

    override getRotation(): number {
        return 0;
    }

    override setPitch(): this["map"] {
        return this.map;
    }

    override setRotation(): void {
        // Leaflet uses a flat, north-aligned camera.
    }
}

export class LeafletMap extends L7LeafletMap {
    protected override getServiceConstructor(): typeof LeafletMapService {
        return LeafletMapService;
    }
}
