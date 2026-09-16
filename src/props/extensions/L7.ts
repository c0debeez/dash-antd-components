import { DashBaseProps } from "props/shared/dash";
import type { FunctionProps } from "props/shared/common";

export type L7ControlPosition =
    | "topright"
    | "topleft"
    | "bottomright"
    | "bottomleft"
    | "topcenter"
    | "bottomcenter"
    | "leftcenter"
    | "rightcenter"
    | "lefttop"
    | "righttop"
    | "leftbottom"
    | "rightbottom";

export interface L7SceneOptions {
    /** L7 logo position. Defaults to bottomleft. */
    logoPosition?: L7ControlPosition;
    /** Whether the L7 logo is visible. Defaults to true. */
    logoVisible?: boolean;
    /** Whether multisample antialiasing is enabled. Defaults to true. */
    antialias?: boolean;
    /** Whether the stencil buffer is enabled. Defaults to true. */
    stencil?: boolean;
    /** Whether the drawing buffer is preserved for export. Defaults to false. */
    preserveDrawingBuffer?: boolean;
    /** Renderer name. Defaults to device. */
    renderer?: "device" | "regl";
    /** Whether Scene animations are enabled. */
    animate?: boolean;
    /** Whether Scene debugging is enabled. Defaults to false. */
    debug?: boolean;
    /** Picking framebuffer scale. Defaults to 1. */
    pickBufferScale?: number;
    /** Default options used by Scene.fitBounds. Defaults to {animate: false}. */
    fitBoundsOptions?: Record<string, unknown>;
    /** Whether the multipass renderer is enabled. */
    enableMultiPassRenderer?: boolean;
    /** Whether the experimental WebGPU renderer is enabled. */
    enableWebGPU?: boolean;
    /** URL of the WebGPU shader compiler. */
    shaderCompilerPath?: string;
}

export interface L7ViewState {
    /** Target center as [longitude, latitude]. */
    center?: [number, number];
    /** Target zoom level. */
    zoom?: number;
    /** Target camera pitch in degrees. */
    pitch?: number;
    /** Target camera rotation in degrees. */
    rotation?: number;
    /** Fit the camera to these geographic bounds. */
    bounds?: [[number, number], [number, number]];
    /** Per-update options passed to Scene.fitBounds. */
    fitBoundsOptions?: Record<string, unknown>;
}

export interface L7LeafletTileOptions {
    /** Tile server subdomains, such as 0 through 7 for Tianditu. */
    subdomains?: string | string[];
    /** HTML attribution displayed by Leaflet. */
    attribution?: string;
    /** Minimum zoom level at which tiles are requested. */
    minZoom?: number;
    /** Maximum zoom level at which tiles are requested. */
    maxZoom?: number;
    /** Tile size in pixels. Defaults to 256. */
    tileSize?: number;
    /** Zoom offset applied to tile requests. Defaults to 0. */
    zoomOffset?: number;
}

export interface L7Map {
    /** Map adapter. Defaults to L7's built-in Map. */
    type?: "Map" | "Gaode" | "Baidu" | "Tencent" | "Mapbox" | "MapLibre" | "Leaflet" | "Tianditu" | "Google" | "Earth";
    /** Initial center as [longitude, latitude]. */
    center?: [number, number];
    /** Initial zoom level. */
    zoom?: number;
    /** Minimum zoom level. */
    minZoom?: number;
    /** Maximum zoom level. */
    maxZoom?: number;
    /** Camera pitch in degrees. */
    pitch?: number;
    /** Camera rotation in degrees. */
    rotation?: number;
    /** Camera bearing in degrees clockwise from north. */
    bearing?: number;
    /** Minimum camera pitch in degrees. Defaults to 0 in the standalone Map. */
    minPitch?: number;
    /** Maximum camera pitch in degrees. Defaults to 60 in the standalone Map. */
    maxPitch?: number;
    /** Whether map rotation is enabled. Defaults to true. */
    rotateEnable?: boolean;
    /** Whether mouse, touch, and keyboard interaction is enabled. Defaults to true. */
    interactive?: boolean;
    /** Whether scroll-wheel zoom is enabled. Defaults to true. */
    scrollZoom?: boolean | Record<string, unknown>;
    /** Whether Shift-drag box zoom is enabled. Defaults to true. */
    boxZoom?: boolean;
    /** Whether drag rotation is enabled. Defaults to true. */
    dragRotate?: boolean;
    /** Whether drag panning is enabled. Defaults to true. */
    dragPan?: boolean | Record<string, unknown>;
    /** Whether keyboard map controls are enabled. Defaults to true. */
    keyboard?: boolean;
    /** Whether double-click zoom is enabled. Defaults to true. */
    doubleClickZoom?: boolean;
    /** Whether touch zoom and rotation are enabled. Defaults to true. */
    touchZoomRotate?: boolean | Record<string, unknown>;
    /** Whether touch pitch gestures are enabled. Defaults to true in the standalone Map. */
    touchPitch?: boolean | Record<string, unknown>;
    /** Cooperative gesture configuration. Defaults to false in the standalone Map. */
    cooperativeGestures?: boolean | Record<string, unknown>;
    /** Whether the native map tracks window resizes. Defaults to true in the standalone Map. */
    trackResize?: boolean;
    /** Whether world copies are rendered beyond +/-180 degrees. Defaults to true. */
    renderWorldCopies?: boolean;
    /** Geographic bounds restricting the viewport. */
    maxBounds?: [[number, number], [number, number]];
    /** Initial geographic bounds. Overrides center and zoom when supported. */
    bounds?: [[number, number], [number, number]];
    /** Options used when fitting the initial bounds. */
    fitBoundsOptions?: Record<string, unknown>;
    /** Bearing threshold that snaps the map back to north. Defaults to 7 degrees. */
    bearingSnap?: number;
    /** Label collision fade duration in milliseconds. Defaults to 300 in the standalone Map. */
    fadeDuration?: number;
    /** Maximum pointer movement still treated as a click. Defaults to 3 pixels in the standalone Map. */
    clickTolerance?: number;
    /** Whether drag rotation may also change pitch. Defaults to true in the standalone Map. */
    pitchWithRotate?: boolean;
    /** Provider map style URL, name, or JSON style. */
    style?: string | Record<string, unknown>;
    /** Leaflet tile-layer options used when style is an x/y/z URL template. */
    tileOptions?: L7LeafletTileOptions;
    /** Browser-visible public map key. Never pass a server-side secret. Configure origin restrictions with the provider. */
    token?: string;
    /** Mapbox-compatible access token alias. It remains browser-visible. */
    accessToken?: string;
    /** Provider SDK version, used by adapters that support version selection. */
    version?: string;
    /** Gaode JavaScript API plugins loaded with the provider SDK. */
    plugin?: string[];
    /** Provider libraries loaded with the SDK, such as Tencent libraries. */
    libraries?: string[];
    /** Virtual map size used by adapters that expose L7 simple coordinates. Defaults to 10000 where supported. */
    mapSize?: number;
    /** Whether the native provider attribution control is shown. Defaults to false in Mapbox and MapLibre adapters. */
    attributionControl?: boolean;
    /** Whether the provider logo is visible when the adapter supports hiding it. Defaults to true. */
    logoVisible?: boolean;
    /** Whether provider coordinates are offset when the adapter supports coordinate offsets. */
    offsetCoordinate?: boolean;
    /** Provider-specific zoom offset. */
    offsetZoom?: number;
    /** Native map antialiasing option. */
    antialias?: boolean;
    /** Gaode view mode. The L7 adapter defaults to 3D. */
    viewMode?: "2D" | "3D";
    /** Additional JSON-safe native map options. The wrapper ignores id, container and mapInstance. */
    options?: Record<string, unknown>;
}

export type L7SourceParserType =
    "csv" | "json" | "geojson" | "image" | "raster" | "rasterRgb" | "rgb" | "ndi" | "rasterTile" | "mvt" | "geojsonvt";

export interface L7GeoJSONVTOptions {
    /** Maximum zoom at which tiles are generated. Defaults to 14. */
    maxZoom?: number;
    /** Maximum zoom level used by the tile index. Defaults to 5. */
    indexMaxZoom?: number;
    /** Maximum point count per tile in the tile index. Defaults to 100000. */
    indexMaxPoints?: number;
    /** Geometry simplification tolerance. Defaults to 3. */
    tolerance?: number;
    /** Internal tile extent. Defaults to 4096. */
    extent?: number;
    /** Tile buffer in extent units. Defaults to 64. */
    buffer?: number;
    /** Whether line metrics are calculated. Defaults to false. */
    lineMetrics?: boolean;
    /** Feature property promoted to feature.id. Defaults to null. */
    promoteId?: string | null;
    /** Whether feature ids are generated. Defaults to true and cannot be combined with promoteId. */
    generateId?: boolean;
    /** Debug logging level. Defaults to 0. */
    debug?: 0 | 1 | 2;
}

export interface L7WMTSOptions {
    /** WMTS layer name. */
    layer: string;
    /** WMTS tile matrix set. */
    tileMatrixset: string;
    /** WMTS response format. */
    format: string;
    /** WMTS protocol version. */
    version?: string;
    /** WMTS style name. */
    style?: string;
    /** Service name. Defaults to WMTS. */
    service?: string;
}

export type L7UpdateTileStrategy = "realtime" | "overlap" | "replace";

export interface L7TileRequestParameters {
    /** Additional HTTP request headers. */
    headers?: Record<string, string>;
    /** HTTP method. Defaults to GET. */
    method?: "GET" | "POST" | "PUT";
    /** JSON-safe request body used by POST and PUT requests. */
    body?: string;
    /** Expected response payload. */
    type?: "string" | "json" | "arrayBuffer";
    /** Browser credentials mode supported by L7's request helper. */
    credentials?: "same-origin" | "include";
    /** Whether browser resource timing is collected. */
    collectResourceTiming?: boolean;
}

export interface L7TileBand {
    /** URL template for one raster band. */
    url: string;
    /** Band indexes read from this URL. */
    bands: number[];
}

export interface L7SourceParser {
    /** Parser selected for the source. GeoJSON is inferred when parser is omitted. */
    type: L7SourceParserType;
    /** Longitude or start-longitude field for JSON and CSV data. */
    x?: string;
    /** Latitude or start-latitude field for JSON and CSV data. */
    y?: string;
    /** End-longitude field for line data. */
    x1?: string;
    /** End-latitude field for line data. */
    y1?: string;
    /** Coordinate field name, or four image corner coordinates. */
    coordinates?: string | [[number, number], [number, number], [number, number], [number, number]];
    /** Geometry field name for tabular data. */
    geometry?: string;
    /** Tile size in pixels. Defaults to 256 for tile parsers. */
    tileSize?: number;
    /** Minimum source tile zoom. */
    minZoom?: number;
    /** Maximum source tile zoom. */
    maxZoom?: number;
    /** Tile request zoom offset. Defaults to 0. */
    zoomOffset?: number;
    /** Geographic extent as [minLng, minLat, maxLng, maxLat]. */
    extent?: [number, number, number, number];
    /** Raster width in pixels. */
    width?: number;
    /** Raster height in pixels. */
    height?: number;
    /** Minimum raster value. */
    min?: number;
    /** Maximum raster value. */
    max?: number;
    /** Raster tile payload type. Defaults to image for rasterTile. */
    dataType?:
        | "image"
        | "customImage"
        | "arraybuffer"
        | "rgb"
        | "terrainRGB"
        | "customRGB"
        | "customArrayBuffer"
        | "customTerrainRGB";
    /** Tile replacement strategy. Defaults to replace. */
    updateStrategy?: L7UpdateTileStrategy;
    /** Whether tile x coordinates wrap around the world. Defaults to true for MVT and raster tiles. */
    warp?: boolean;
    /** Request options forwarded by tile and image loaders. */
    requestParameters?: L7TileRequestParameters;
    /** Feature id field for vector tiles. */
    featureId?: string;
    /** Source layer selected from vector tiles. */
    sourceLayer?: string;
    /** Coordinate system identifier used by the parser. */
    coord?: string;
    /** GeoJSON VT tiling options. */
    geojsonvtOptions?: L7GeoJSONVTOptions;
    /** WMTS service options. */
    wmtsOptions?: L7WMTSOptions;
    /** Named FunctionProps used to decode raster data. */
    format?: FunctionProps;
    /** JSON expression, raster operation object, or named FunctionProps. */
    operation?: unknown[] | Record<string, unknown> | FunctionProps;
    /** Named FunctionProps used to load custom tile data. */
    getCustomData?: FunctionProps;
    /** Named FunctionProps used to build a tile URL. */
    getURLFromTemplate?: FunctionProps;
    /** Named FunctionProps used to transform a tile response. */
    transformResponse?: FunctionProps;
}

export type L7AggregateMethod = "count" | "max" | "min" | "sum" | "mean";

export interface L7AggregateTransform {
    /** Grid or hexagon spatial aggregation. */
    type: "grid" | "hexagon";
    /** Grid or hexagon radius in meters. */
    size: number;
    /** Field to aggregate. */
    field?: string;
    /** Built-in aggregation method or a registered FunctionProps reference. */
    method?: L7AggregateMethod | FunctionProps;
}

export interface L7JoinTransform {
    /** Join business data onto parsed geographic features. */
    type: "join";
    /** Field in the business data. */
    sourceField: string;
    /** Field in the geographic feature properties. */
    targetField: string;
    /** JSON business records to join. */
    data: unknown[];
}

export interface L7CallbackTransform {
    /** Map each feature or filter features. */
    type: "map" | "filter";
    /** Registered FunctionProps reference called for each feature. */
    callback: FunctionProps;
}

export type L7SourceTransform = L7AggregateTransform | L7JoinTransform | L7CallbackTransform | Record<string, unknown>;

export interface L7ClusterOptions {
    /** Cluster radius in pixels. Defaults to 40. */
    radius?: number;
    /** Minimum zoom at which clustering applies. Defaults to 0. */
    minZoom?: number;
    /** Maximum zoom at which clustering applies. Defaults to 16. */
    maxZoom?: number;
    /** Initial zoom used to calculate clusters. */
    zoom?: number;
    /** Geographic bounds used to calculate clusters. */
    bbox?: [number, number, number, number];
    /** Field aggregated within each cluster. */
    field?: string;
    /** Built-in aggregation method or a registered FunctionProps reference. */
    method?: L7AggregateMethod | FunctionProps;
}

export interface L7SourceOptions {
    /** Data parser configuration. Omit for GeoJSON data. */
    parser?: L7SourceParser;
    /** Data transforms applied after parsing. */
    transforms?: L7SourceTransform[];
    /** Enable point clustering. Defaults to false and only applies to point data. */
    cluster?: boolean;
    /** Point-cluster configuration. */
    clusterOptions?: L7ClusterOptions;
    /** Whether source updates trigger rendering automatically. */
    autoRender?: boolean;
}

export interface L7Source {
    /** GeoJSON, JSON records, CSV text, raster data, image URL, or tile URL template accepted by the parser. */
    data: unknown;
    /** JSON-safe Source configuration for parser, transforms, point clustering, and automatic rendering. */
    options?: L7SourceOptions;
}

export type L7BlendMode = "normal" | "additive" | "subtractive" | "min" | "max" | "none";

export interface L7LayerOptions {
    /** Whether the layer is initially visible. Defaults to true. Prefer the top-level visible shorthand. */
    visible?: boolean;
    /** Layer drawing order. Higher values render above lower values. Defaults to 0. */
    zIndex?: number;
    /** Minimum map zoom at which the layer is visible. Defaults to -1. */
    minZoom?: number;
    /** Maximum map zoom at which the layer is visible. Defaults to 24. */
    maxZoom?: number;
    /** Fit the map to the layer bounds after source initialization. Defaults to false. */
    autoFit?: boolean;
    /** Options passed to the automatic fitBounds operation. */
    fitBoundsOptions?: Record<string, unknown>;
    /** Extra picking radius in pixels. Defaults to 0. */
    pickingBuffer?: number;
    /** Layer blend mode. Defaults to normal. */
    blend?: L7BlendMode;
    /** Whether pointer events continue to lower layers. Defaults to false. */
    enablePropagation?: boolean;
    /** Improve numeric precision by encoding coordinates relative to a local origin. */
    enableRelativeCoordinates?: boolean;
    /** Legacy mask switch accepted by native layer implementations. */
    mask?: boolean;
    /** Stable ids of layers used as masks. Native layer instances are resolved by the wrapper. */
    maskLayers?: string[];
    /** Whether configured masks are enabled. Defaults to true. */
    enableMask?: boolean;
    /** Whether the inside of the mask is retained. */
    maskInside?: boolean;
    /** How multiple masks are combined. Defaults to and. */
    maskOperation?: "and" | "or";
    /** Enable feature picking. Defaults to true. */
    enablePicking?: boolean;
    /** Feature id field used by supported layers. */
    featureId?: string;
    /** Vector-tile source layer used by supported layers. */
    sourceLayer?: string;
}

export interface L7ChannelMapping {
    /** Data field used by the visual channel. */
    field: string;
    /** Constant values, a range, or a registered FunctionProps callback. */
    values?: unknown;
}

export type L7Shape = string | string[] | L7ChannelMapping;
export type L7Color = string | string[] | L7ChannelMapping;
export type L7Size = number | number[] | L7ChannelMapping;
export type L7Rotate = number | L7ChannelMapping;
export type L7Texture = string | string[] | L7ChannelMapping;
export type L7Filter = FunctionProps | L7ChannelMapping;

export type L7PointBuiltinShape =
    | "circle"
    | "square"
    | "triangle"
    | "hexagon"
    | "pentagon"
    | "octogon"
    | "hexagram"
    | "rhombus"
    | "vesica"
    | "cylinder"
    | "triangleColumn"
    | "hexagonColumn"
    | "squareColumn"
    | "text"
    | "image"
    | "simple"
    | "dot"
    | "radar";

/** Built-in PointLayer shape or an image name registered through images. */
export type L7PointShapeName = L7PointBuiltinShape | (string & {});
export type L7PointShape = L7PointShapeName | L7PointShapeName[] | L7ChannelMapping;

export type L7PointAnchor =
    | "center"
    | "top"
    | "top-right"
    | "right"
    | "bottom-right"
    | "bottom"
    | "bottom-left"
    | "left"
    | "top-left"
    | "bottom-center";

export interface L7OpacityLinear {
    /** Whether vertical opacity interpolation is enabled. */
    enable: boolean;
    /** Opacity interpolation direction. Defaults to up. */
    dir: "up" | "down";
}

export interface L7PointStyle {
    /** Point opacity. Defaults to 1. */
    opacity?: number;
    /** Border opacity. Defaults to 1. */
    strokeOpacity?: number;
    /** Border width in pixels. Defaults to 0. */
    strokeWidth?: number;
    /** Border color. Defaults to #fff. */
    stroke?: string;
    /** Blur radius. Defaults to 0. */
    blur?: number;
    /** Pixel offset. Defaults to [0, 0]. */
    offsets?: [number, number];
    /** Rotation angle in degrees. Defaults to 0. */
    rotation?: number;
    /** Size unit. Defaults to pixel. */
    unit?: "pixel" | "meter";
    /** Height above the map surface. Defaults to 0. */
    raisingHeight?: number;
    /** Whether height remains fixed while zooming. Defaults to false. */
    heightfixed?: boolean;
    /** Whether depth testing is enabled. */
    depth?: boolean;
    /** Whether 3D columns participate in lighting. Defaults to true. */
    lightEnable?: boolean;
    /** Whether symbols always face the camera. Defaults to true. */
    billboard?: boolean;
    /** Symbol anchor. */
    anchor?: L7PointAnchor;
    /** Text offset in pixels. */
    textOffset?: [number, number];
    /** Text anchor. */
    textAnchor?: L7PointAnchor;
    /** Text character spacing. */
    spacing?: number;
    /** Text collision padding. */
    padding?: [number, number];
    /** Text background color. */
    backgroundColor?: string;
    /** Text background padding. */
    backgroundPadding?: number | [number, number];
    /** Text background radius. */
    backgroundRadius?: number;
    /** Text background shape. */
    backgroundShape?: "rect" | "circle" | "circle-rect";
    /** Text halo width. */
    halo?: number;
    /** Text gamma correction. */
    gamma?: number;
    /** Text font weight. */
    fontWeight?: string | number;
    /** Text font family. Defaults to the ConfigProvider font family. */
    fontFamily?: string;
    /** Whether text may overlap other text. */
    textAllowOverlap?: boolean;
    /** Whether symbols may overlap. */
    allowOverlap?: boolean;
    /** Whether picking participates in lighting. */
    pickLight?: boolean;
    /** Start color for 3D column gradients. */
    sourceColor?: string;
    /** End color for 3D column gradients. */
    targetColor?: string;
    /** Vertical opacity interpolation for 3D columns. */
    opacityLinear?: L7OpacityLinear;
    /** Radar rotation speed. Defaults to 1. */
    speed?: number;
    /** Relative coordinate origin. */
    relativeOrigin?: number[];
    /** Coordinate system override. */
    coord?: string;
    /** Feature id field used by supported point sources. */
    featureId?: string;
    /** Vector-tile source layer. */
    sourceLayer?: string;
    /** Additional native PointLayer style settings. */
    [key: string]: unknown;
}

export type L7LineShape = "line" | "arc" | "arc3d" | "greatcircle" | "wall" | "flowline" | "simple";
export type L7ArrowType = "circle" | "triangle" | "rect" | "diamond" | "classic" | "halfTriangle" | "none";

export interface L7ArrowOptions {
    type: L7ArrowType;
    width?: number;
    height?: number;
    radius?: number;
}

export interface L7LineSymbol {
    source: L7ArrowType | L7ArrowOptions;
    target: L7ArrowType | L7ArrowOptions;
}

export interface L7ColorRamp {
    type?: "cat" | "linear" | "quantize" | "custom";
    positions: number[];
    colors: string[];
}

export interface L7LineStyle {
    /** Line opacity. Defaults to 1. */
    opacity?: number;
    /** Solid or dashed line. Defaults to solid. */
    lineType?: "solid" | "dash";
    /** Dash and gap lengths used when lineType is dash. */
    dashArray?: [number, number];
    /** Number of generated line segments. */
    segmentNumber?: number;
    /** Whether the texture or animation follows the forward direction. */
    forward?: boolean;
    /** Enable texture rendering. Defaults to false. */
    lineTexture?: boolean;
    /** Texture spacing in pixels. Defaults to 100. */
    iconStep?: number;
    /** Texture repeat count used by wall lines. Defaults to 1. */
    iconStepCount?: number;
    /** Texture blending mode. Defaults to normal. */
    textureBlend?: "normal" | "replace";
    /** Gradient interpolation direction. Defaults to vertical. */
    linearDir?: "vertical" | "horizontal";
    /** Gradient start color. */
    sourceColor?: string;
    /** Gradient end color. */
    targetColor?: string;
    /** Arc curvature offset. */
    thetaOffset?: number;
    /** Global height of arc3d lines. Defaults to 10. */
    globalArcHeight?: number;
    /** Scale applied to per-vertex line heights. Defaults to 20. */
    vertexHeightScale?: number;
    /** Line border width. */
    borderWidth?: number;
    /** Line border color. */
    borderColor?: string;
    /** Stroke width for line and flowline models. */
    strokeWidth?: number;
    /** Stroke color for line and flowline models. */
    stroke?: string;
    /** Flowline stroke opacity. Defaults to 1. */
    strokeOpacity?: number;
    /** Antialiasing opacity at the start, center, and end of the line. */
    blur?: [number, number, number];
    /** Arrow symbols rendered at the source and target endpoints. */
    symbol?: L7LineSymbol;
    /** Color ramp used by supported line models. */
    rampColors?: L7ColorRamp;
    /** Gap width used by flowline. Defaults to 2. */
    gapWidth?: number;
    /** Source and target endpoint offsets used by flowline. */
    offsets?: [number, number];
    /** Height above the map surface. Defaults to 0. */
    raisingHeight?: number;
    /** Whether wall or elevated line height remains fixed while zooming. */
    heightfixed?: boolean;
    /** Whether depth testing is enabled. */
    depth?: boolean;
    /** Relative coordinate origin. */
    relativeOrigin?: number[];
    /** Coordinate system override. */
    coord?: string;
    /** Feature id field used by supported line sources. */
    featureId?: string;
    /** Vector-tile source layer. */
    sourceLayer?: string;
    /** Enable feature picking. */
    enablePicking?: boolean;
    /** Enable worker processing where supported. */
    workerEnabled?: boolean;
    /** Additional native LineLayer style settings. */
    [key: string]: unknown;
}

export type L7PolygonBuiltinShape = "fill" | "extrude" | "extrusion" | "line" | "water" | "ocean";
/** Built-in PolygonLayer shape, point-style shape, or an image name registered through images. */
export type L7PolygonShapeName = L7PolygonBuiltinShape | L7PointShapeName;
export type L7PolygonShape = L7PolygonShapeName | L7PolygonShapeName[] | L7ChannelMapping;

export interface L7PolygonOpacityLinear {
    /** Whether radial opacity interpolation is enabled. */
    enable: boolean;
    /** Opacity interpolation direction. Defaults to in. */
    dir: "in" | "out";
}

export interface L7PolygonStyle {
    /** Polygon opacity. Defaults to 1. */
    opacity?: number;
    /** Border color used by supported fill and line models. */
    stroke?: string;
    /** Border width used by supported fill and line models. */
    strokeWidth?: number;
    /** Border opacity used by supported fill and line models. */
    strokeOpacity?: number;
    /** Whether depth testing is enabled. */
    depth?: boolean;
    /** Height above the map surface. Defaults to 0. */
    raisingHeight?: number;
    /** Whether extruded height remains fixed while zooming. Defaults to false. */
    heightfixed?: boolean;
    /** Relative coordinate origin. */
    relativeOrigin?: number[];
    /** Coordinate system override. */
    coord?: string;
    /** Radial opacity interpolation for fill polygons. */
    opacityLinear?: L7PolygonOpacityLinear;
    /** Whether the top surface of an extruded polygon is rendered. Defaults to true. */
    topsurface?: boolean;
    /** Whether the side surfaces of an extruded polygon are rendered. Defaults to true. */
    sidesurface?: boolean;
    /** Texture URL applied to an extruded polygon. */
    mapTexture?: string;
    /** Gradient start color for extruded polygon sides. */
    sourceColor?: string;
    /** Gradient end color for extruded polygon sides. */
    targetColor?: string;
    /** Whether extruded polygons participate in lighting. */
    pickLight?: boolean;
    /** Base height used by the extrusion model. Defaults to 0. */
    extrusionBase?: number;
    /** Texture URL used by the water model. */
    waterTexture?: string;
    /** Water animation speed. Defaults to 0.5 for the water model. */
    speed?: number;
    /** Primary ocean color. Defaults to #6D99A8. */
    watercolor?: string;
    /** Secondary ocean color. Defaults to #0F121C. */
    watercolor2?: string;
    /** Feature id field used by supported polygon sources. */
    featureId?: string;
    /** Vector-tile source layer. */
    sourceLayer?: string;
    /** Additional native PolygonLayer style settings. */
    [key: string]: unknown;
}

export interface L7ImageParser {
    /** Image source parser. */
    type: "image";
    /** Rectangular image extent as [west, south, east, north]. */
    extent?: [number, number, number, number];
    /** Image corners in top-left, top-right, bottom-right, bottom-left order. */
    coordinates?: [[number, number], [number, number], [number, number], [number, number]];
    /** JSON-safe image request options, excluding the URL supplied through source.data. */
    requestParameters?: Record<string, unknown>;
}

export interface L7ImageSourceOptions {
    /** Image parser and geographic placement. */
    parser: L7ImageParser;
    /** Whether source updates trigger rendering automatically. */
    autoRender?: boolean;
}

export interface L7ImageSource {
    /** Image URL, Base64 data URL, or multiple image URLs accepted by L7. */
    data: string | string[];
    /** Image parser configuration. */
    options: L7ImageSourceOptions;
}

export interface L7ImageStyle {
    /** Image opacity from 0 to 1. Defaults to 1. */
    opacity?: number;
    /** Image brightness multiplier. Defaults to 1. */
    brightness?: number;
    /** Image contrast multiplier. Defaults to 1. */
    contrast?: number;
    /** Image saturation multiplier. Defaults to 1. */
    saturation?: number;
    /** Image gamma exponent. Defaults to 1. */
    gamma?: number;
}

export type L7RasterParserType = "raster" | "rasterRgb" | "rgb" | "ndi" | "image" | "rasterTile";

export interface L7RasterParser {
    /** Raster parser or raster-tile parser selected for the source. */
    type: L7RasterParserType;
    /** Geographic extent as [west, south, east, north]. */
    extent?: [number, number, number, number];
    /** Raster corners in top-left, top-right, bottom-right, bottom-left order. */
    coordinates?: [[number, number], [number, number], [number, number], [number, number]];
    /** Raster width in pixels for non-tiled data. */
    width?: number;
    /** Raster height in pixels for non-tiled data. */
    height?: number;
    /** Minimum source value supplied by a raster decoder. */
    min?: number;
    /** Maximum source value supplied by a raster decoder. */
    max?: number;
    /** Band indexes used by rgb (three bands) or ndi (two bands). */
    bands?: number[];
    /** Lower and upper histogram cut ratios used by the rgb parser. */
    countCut?: [number, number];
    /** Red-channel source range used by the rgb parser. */
    RMinMax?: [number, number];
    /** Green-channel source range used by the rgb parser. */
    GMinMax?: [number, number];
    /** Blue-channel source range used by the rgb parser. */
    BMinMax?: [number, number];
    /** Tile size in pixels. Defaults to 256 for rasterTile. */
    tileSize?: number;
    /** Minimum source tile zoom. */
    minZoom?: number;
    /** Maximum source tile zoom. */
    maxZoom?: number;
    /** Tile request zoom offset. Defaults to 0. */
    zoomOffset?: number;
    /** Raster tile payload type. Defaults to image for rasterTile. */
    dataType?:
        | "image"
        | "customImage"
        | "arraybuffer"
        | "rgb"
        | "terrainRGB"
        | "customRGB"
        | "customArrayBuffer"
        | "customTerrainRGB";
    /** Tile replacement strategy. Defaults to replace. */
    updateStrategy?: L7UpdateTileStrategy;
    /** Whether tile x coordinates wrap around the world. Defaults to true for rasterTile. */
    warp?: boolean;
    /** JSON-safe request options forwarded to image and tile loaders. */
    requestParameters?: L7TileRequestParameters;
    /** Named FunctionProps used to decode raster data. */
    format?: FunctionProps;
    /** Raster band operation or named FunctionProps. */
    operation?: unknown[] | Record<string, unknown> | FunctionProps;
    /** Named FunctionProps used to load custom tile data. */
    getCustomData?: FunctionProps;
    /** Named FunctionProps used to build a tile URL. */
    getURLFromTemplate?: FunctionProps;
    /** Named FunctionProps used to transform a tile response. */
    transformResponse?: FunctionProps;
}

export interface L7RasterSourceOptions {
    /** Raster parser and geographic placement configuration. */
    parser: L7RasterParser;
    /** Whether source updates trigger rendering automatically. */
    autoRender?: boolean;
}

export interface L7RasterSource {
    /** JSON raster values, URL template, URL array, or raster band descriptors accepted by the selected parser. */
    data:
        string | string[] | number[] | number[][] | L7TileBand[] | Record<string, unknown> | Record<string, unknown>[];
    /** Raster source configuration. */
    options: L7RasterSourceOptions;
}

export interface L7RasterStyle {
    /** Raster opacity from 0 to 1. Defaults to 1. */
    opacity?: number;
    /** Display value domain for single-band and terrain rasters. */
    domain?: [number, number];
    /** Source value treated as missing data. Defaults to -9999999 for single-band rasters and 0 for RGB rasters. */
    noDataValue?: number;
    /** Whether values below domain are clamped. Defaults to true. */
    clampLow?: boolean;
    /** Whether values above domain are clamped. Defaults to clampLow. */
    clampHigh?: boolean;
    /** Color ramp for single-band and terrain rasters. */
    rampColors?: L7ColorRamp;
    /** Maximum displayed red-channel value for RGB rasters. */
    channelRMax?: number;
    /** Maximum displayed green-channel value for RGB rasters. */
    channelGMax?: number;
    /** Maximum displayed blue-channel value for RGB rasters. */
    channelBMax?: number;
    /** Terrain RGB red-channel scale. Defaults to 6553.6. */
    rScaler?: number;
    /** Terrain RGB green-channel scale. Defaults to 25.6. */
    gScaler?: number;
    /** Terrain RGB blue-channel scale. Defaults to 0.1. */
    bScaler?: number;
    /** Terrain RGB decoded-value offset. Defaults to 10000. */
    offset?: number;
}

export type L7GeometryShape = "plane" | "sprite" | "billboard";

export interface L7GeometryStyle {
    /** Geometry opacity from 0 to 1. Defaults to 1. */
    opacity?: number;
    /** Texture URL used by plane and sprite geometry. */
    mapTexture?: string;
    /** Height-map texture URL used by plane geometry. */
    terrainTexture?: string;
    /** Geometry center as [longitude, latitude]. Defaults to [120, 30]. */
    center?: [number, number];
    /** Plane or billboard width. Defaults to 1. */
    width?: number;
    /** Plane or billboard height. Defaults to 1. */
    height?: number;
    /** Number of horizontal plane segments. Defaults to 1. */
    widthSegments?: number;
    /** Number of vertical plane segments. Defaults to 1. */
    heightSegments?: number;
    /** Plane vertices below this terrain height are clipped. Defaults to 0 when terrainTexture is set. */
    terrainClipHeight?: number;
    /** Named FunctionProps converting terrain texture RGB channels to height. Defaults to r + g + b. */
    rgb2height?: FunctionProps;
    /** Billboard drawing-canvas width. Defaults to 1. */
    canvasWidth?: number;
    /** Billboard drawing-canvas height. Defaults to 1. */
    canvasHeight?: number;
    /** Named FunctionProps drawing the billboard texture on an HTML canvas. */
    drawCanvas?: FunctionProps;
    /** Sprite movement direction. Defaults to down. */
    spriteAnimate?: "up" | "down";
    /** Sprite distribution radius. Defaults to 10. */
    spriteRadius?: number;
    /** Number of sprites. Defaults to 100. */
    spriteCount?: number;
    /** Native sprite speed option. */
    spriteSpeed?: number;
    /** Upper sprite height. Defaults to 300. */
    spriteTop?: number;
    /** Lower sprite height. Defaults to -10. */
    spriteBottom?: number;
    /** Sprite height increment per animation frame. Defaults to 10. */
    spriteUpdate?: number;
    /** Sprite display scale. Defaults to 1. */
    spriteScale?: number;
}

export interface L7CityBuildingSweep {
    /** Whether the circular sweep is enabled. Defaults to false. */
    enable: boolean;
    /** Sweep radius relative to the city extent. Defaults to 1. */
    sweepRadius: number;
    /** Sweep color. Defaults to rgb(255, 255, 255). */
    sweepColor: string;
    /** Sweep animation speed. Defaults to 0.4. */
    sweepSpeed: number;
    /** Optional sweep center as [longitude, latitude]. Defaults to the data center. */
    sweepCenter?: [number, number];
}

export interface L7CityBuildingStyle extends Record<string, unknown> {
    /** Building opacity from 0 to 1. Defaults to 1. */
    opacity?: number;
    /** Building base color. Defaults to rgb(16,16,16). */
    baseColor?: string;
    /** Roof and illuminated-window color. Defaults to rgb(255,176,38). */
    brightColor?: string;
    /** Unlit-window color. Defaults to rgb(30,60,89). */
    windowColor?: string;
    /** Initial light time. Defaults to 0; layer.light takes precedence. */
    time?: number;
    /** Circular sweep-light configuration. */
    sweep?: L7CityBuildingSweep;
}

export interface L7CanvasLayerOptions {
    /** Canvas stacking order. L7 enforces a minimum of 3; defaults to 3. */
    zIndex?: number;
    /** Drawing context. Defaults to canvas2d. */
    contextType?: "canvas2d" | "webgl" | "webgl2" | "webgpu";
    /** Named FunctionProps returning the canvas rendering context. */
    getContext?: FunctionProps;
    /** Redraw continuously while the map changes or only after interaction ends. Defaults to change. */
    trigger?: "change" | "end";
}

export interface L7ScaleConfig {
    type?:
        | "linear"
        | "power"
        | "log"
        | "identity"
        | "time"
        | "quantile"
        | "quantize"
        | "threshold"
        | "diverging"
        | "sequential"
        | "cat"
        | "custom";
    neutral?: number;
    field?: string;
    unknown?: unknown;
    ticks?: unknown[];
    nice?: boolean;
    clamp?: boolean;
    format?: FunctionProps;
    domain?: unknown[];
    range?: unknown[];
}

export interface L7AnimateOptions {
    /** Whether animation is enabled. Native animation objects require this field. */
    enable?: boolean;
    type?: string;
    interval?: number;
    duration?: number;
    trailLength?: number;
    repeat?: number;
    speed?: number;
    rings?: number;
}

export interface L7ActiveOptions {
    color: string | number[];
    mix?: number;
}

export interface L7LayerBase {
    /** Stable, unique layer identifier. */
    id: string;
    /** Layer data and Source configuration. Replacing data maps to Source.setData; Source instances and methods remain wrapper-owned. */
    source: L7Source;
    /** JSON-safe BaseLayer constructor options. The wrapper maps id to the native layer name and resolves maskLayers from layer ids. */
    options?: L7LayerOptions;
    /** Texture name or field mapping. Register texture images through the component images prop first. */
    texture?: L7Texture;
    /** Native layer animation configuration. */
    animate?: boolean | L7AnimateOptions;
    /** Hover highlighting. Defaults to false. */
    active?: boolean | L7ActiveOptions;
    /** Click selection. Defaults to false; repeat clicks toggle the selected feature in each layer. */
    select?: boolean | L7ActiveOptions;
    /** Whether to display this layer. Defaults to true. */
    visible?: boolean;
}

export interface L7EncodedLayer extends L7LayerBase {
    /** Shape constant or {field, values}. Function-valued mappings use registered FunctionProps. */
    shape?: L7Shape;
    /** Color constant or {field, values}. Defaults to ConfigProvider primary color except raster/image layers. */
    color?: L7Color;
    /** Size constant or {field, values}; 3D points accept [width, width, height]. */
    size?: L7Size;
    /** Rotation constant or {field, values}. */
    rotate?: L7Rotate;
    /** Filter mapping as {field, values}, using FunctionProps for predicates. */
    filter?: L7Filter;
    /** Field-keyed native scale configuration. */
    scale?: Record<string, L7ScaleConfig>;
    /** Native layer style; explicit values override default theme colors and text font. */
    style?: Record<string, unknown>;
}

export interface L7PointLayer extends L7EncodedLayer {
    type: "point";
    /** Point shape, registered image name, or field mapping. */
    shape?: L7PointShape;
    /** PointLayer-specific style configuration. */
    style?: L7PointStyle;
}

export interface L7LineLayer extends L7LayerBase {
    type: "line";
    /** Native LineLayer model. Dashed lines use style.lineType rather than shape. */
    shape?: L7LineShape;
    color?: L7Color;
    /** Constant line width or field mapping. Elevated lines may use [width, height]. */
    size?: L7Size;
    filter?: L7Filter;
    scale?: Record<string, L7ScaleConfig>;
    /** LineLayer-specific style configuration. */
    style?: L7LineStyle;
}

export interface L7PolygonLayer extends L7LayerBase {
    type: "polygon";
    /** Polygon model, point-style shape, registered image name, or field mapping. */
    shape?: L7PolygonShape;
    color?: L7Color;
    /** Constant height or field mapping. For extrude and extrusion, size controls polygon height. */
    size?: L7Size;
    filter?: L7Filter;
    scale?: Record<string, L7ScaleConfig>;
    /** PolygonLayer-specific style configuration. */
    style?: L7PolygonStyle;
}

export interface L7ImageLayer extends L7LayerBase {
    type: "image";
    /** Image URL and parser placement configuration. */
    source: L7ImageSource;
    /** ImageLayer-specific color adjustment settings. */
    style?: L7ImageStyle;
}

export interface L7RasterLayer extends L7LayerBase {
    type: "raster";
    /** Raster values, image URL, or tile URL and parser configuration. */
    source: L7RasterSource;
    /** RasterLayer-specific color, channel, and terrain decoding settings. */
    style?: L7RasterStyle;
}

export interface L7TileDebugLayer {
    /** Stable, unique layer identifier. */
    id: string;
    /** Display tile boundaries and z/x/y identifiers using L7's built-in debug source. */
    type: "tileDebug";
    /** JSON-safe BaseLayer constructor options. Defaults to zIndex 10000 in L7. */
    options?: L7LayerOptions;
    /** Optional native debug-layer style overrides. */
    style?: Record<string, unknown>;
    /** Whether to display this layer. Defaults to true. */
    visible?: boolean;
}

export interface L7HeatmapLayer extends L7EncodedLayer {
    type: "heatmap";
}

export interface L7GeometryLayer extends Omit<L7EncodedLayer, "source" | "shape" | "style"> {
    type: "geometry";
    /** Optional source override. GeometryLayer uses L7's built-in single-point source when omitted. */
    source?: L7Source;
    /** Geometry model. Defaults to plane when omitted or unsupported. */
    shape?: L7GeometryShape;
    /** Geometry-specific plane, sprite, and billboard style configuration. */
    style?: L7GeometryStyle;
}

export interface L7CanvasLayer {
    /** Stable, unique layer identifier. */
    id: string;
    type: "canvas";
    /** JSON-safe CanvasLayer constructor options. */
    options?: L7CanvasLayerOptions;
    /** Named FunctionProps receiving the browser-only canvas render parameters. */
    draw: FunctionProps;
    /** Whether to display this layer. Defaults to true. */
    visible?: boolean;
}

export interface L7CityBuildingLayer extends L7LayerBase {
    type: "cityBuilding";
    /** Building color constant or field mapping. */
    color?: L7Color;
    /** Building height constant or field mapping. */
    size?: L7Size;
    filter?: L7Filter;
    scale?: Record<string, L7ScaleConfig>;
    /** CityBuildingLayer-specific window, lighting, and sweep settings. */
    style?: L7CityBuildingStyle;
    /** Declarative value passed to CityBuildingLayer.setLight(time). */
    light?: number;
}

export type L7Layer =
    | L7PointLayer
    | L7LineLayer
    | L7PolygonLayer
    | L7HeatmapLayer
    | L7ImageLayer
    | L7RasterLayer
    | L7TileDebugLayer
    | L7GeometryLayer
    | L7CanvasLayer
    | L7CityBuildingLayer;

export interface L7Marker {
    /** Stable, unique marker identifier. */
    id: string;
    /** Marker position as [longitude, latitude]. */
    lngLat: [number, number];
    /** Native marker color. Omit to use the L7 default marker color. */
    color?: string;
    /** CSS class applied to the native marker element. */
    className?: string;
    /** JSON-safe inline styles applied to the native marker element. */
    style?: Record<string, string | number>;
    /** Marker anchor relative to its position. Defaults to bottom. */
    anchor?:
        | "center"
        | "top"
        | "bottom"
        | "bottom-center"
        | "left"
        | "right"
        | "top-left"
        | "top-right"
        | "bottom-left"
        | "bottom-right";
    /** Pixel offset as [x, y]. Defaults to [0, 0]. */
    offsets?: [number, number];
    /** Whether the marker can be dragged. Defaults to false. */
    draggable?: boolean;
    /** Whether to hide the marker when it overflows the map viewport. */
    overflowHide?: boolean;
    /** JSON-safe application data returned by marker click and hover events. */
    data?: unknown;
}

export interface L7MarkerLayerOptions {
    /** Enable marker clustering. Defaults to false. */
    cluster?: boolean;
    /** Marker-cluster styling and aggregation configuration. */
    clusterOption?: {
        /** CSS class applied to cluster markers. */
        className?: string;
        /** JSON-safe inline styles applied to cluster markers. */
        style?: Record<string, string | number>;
        /** Field aggregated for cluster markers. */
        field?: string;
        /** Cluster aggregation method. */
        method?: "sum" | "max" | "min" | "mean";
        /** Cluster radius in pixels. Defaults to 80. */
        radius?: number;
        /** Maximum clustering zoom. Defaults to 20. */
        maxZoom?: number;
        /** Minimum clustering zoom. Defaults to 0. */
        minZoom?: number;
        /** Initial clustering zoom. */
        zoom?: number;
    };
    /** Defaults applied to every marker unless overridden by that marker. */
    markerOption?: {
        color?: string;
        className?: string;
        style?: Record<string, string | number>;
    };
}

export type L7ControlType =
    | "zoom"
    | "scale"
    | "logo"
    | "fullscreen"
    | "geoLocate"
    | "exportImage"
    | "layerSwitch"
    | "mouseLocation"
    | "mapTheme"
    | "swipe";

export interface L7ControlBase {
    /** Native control class. */
    type: L7ControlType;
    /** Stable identifier used in component event data. */
    id?: string;
    /** Native control name. */
    name?: string;
    /** Position around the map. */
    position?: L7ControlPosition;
    /** CSS class applied to the control container. */
    className?: string;
    /** CSS text applied to the control container. */
    style?: string;
}

export interface L7ButtonControl extends L7ControlBase {
    /** Text displayed in the control button. */
    btnText?: string;
    /** Accessible button title. */
    title?: string;
    /** Whether icon and text use a vertical layout. */
    vertical?: boolean;
}

export interface L7ZoomControl extends L7ControlBase {
    type: "zoom";
    zoomInText?: string;
    zoomInTitle?: string;
    zoomOutText?: string;
    zoomOutTitle?: string;
    /** Display the current zoom value. Defaults to false. */
    showZoom?: boolean;
}

export interface L7ScaleControl extends L7ControlBase {
    type: "scale";
    /** Keep the control width fixed. Defaults to true. */
    lockWidth?: boolean;
    /** Maximum control width in pixels. Defaults to 100. */
    maxWidth?: number;
    /** Display metric units. Defaults to true. */
    metric?: boolean;
    /** Display imperial units. Defaults to false. */
    imperial?: boolean;
    /** Update only after map movement ends. Defaults to false. */
    updateWhenIdle?: boolean;
}

export interface L7LogoControl extends L7ControlBase {
    type: "logo";
    /** Logo image URL. */
    img?: string;
    /** Optional logo link. */
    href?: string | null;
}

export interface L7FullscreenControl extends L7ButtonControl {
    type: "fullscreen";
    exitBtnText?: string;
    exitTitle?: string;
}

export interface L7GeoLocateControl extends L7ButtonControl {
    type: "geoLocate";
    /** Registered FunctionProps mapping the browser position before the map moves. */
    transform?: FunctionProps;
}

export interface L7ExportImageControl extends L7ButtonControl {
    type: "exportImage";
    /** Exported image format. Defaults to png. */
    imageType?: "png" | "jpeg";
}

export interface L7PopperControl extends L7ButtonControl {
    popperPlacement?:
        | "top-start"
        | "top"
        | "top-end"
        | "left-start"
        | "left"
        | "left-end"
        | "bottom-start"
        | "bottom"
        | "bottom-end"
        | "right-start"
        | "right"
        | "right-end";
    popperClassName?: string;
    popperTrigger?: "click" | "hover";
}

export interface L7LayerSwitchControl extends L7PopperControl {
    type: "layerSwitch";
    /** Layer ids, optionally with display names and preview images. Defaults to all layers. */
    layers?: Array<string | { layer: string; name?: string; img?: string }>;
    /** Allow multiple visible layers. Defaults to true. */
    multiple?: boolean;
    defaultValue?: string | string[];
}

export interface L7ControlOptionItem {
    value: string;
    text: string;
    img?: string;
}

export interface L7MapThemeControl extends L7PopperControl {
    type: "mapTheme";
    /** Map style choices. */
    options?: L7ControlOptionItem[];
    defaultValue?: string | string[];
}

export interface L7MouseLocationControl extends L7ControlBase {
    type: "mouseLocation";
    /** Registered FunctionProps formatting or transforming the displayed position. */
    transform?: FunctionProps;
}

export interface L7SwipeControl extends L7ControlBase {
    type: "swipe";
    /** Layer ids displayed on the first side of the divider. */
    layers: string[];
    /** Layer ids displayed on the second side of the divider. */
    rightLayers: string[];
    /** Divider position from 0 to 1. Defaults to 0.5. */
    ratio?: number;
    /** Divider orientation. Defaults to vertical. */
    orientation?: "vertical" | "horizontal";
}

export type L7Control =
    | L7ZoomControl
    | L7ScaleControl
    | L7LogoControl
    | L7FullscreenControl
    | L7GeoLocateControl
    | L7ExportImageControl
    | L7LayerSwitchControl
    | L7MouseLocationControl
    | L7MapThemeControl
    | L7SwipeControl;

export type L7PopupAnchor =
    "center" | "top" | "top-left" | "top-right" | "bottom" | "bottom-left" | "bottom-right" | "left" | "right";

export interface L7PopupBase {
    /** Stable, unique popup identifier. */
    id: string;
    /** Whether the popup is added to the Scene. Defaults to true. */
    visible?: boolean;
    lngLat?: [number, number];
    text?: string;
    /** Trusted HTML string. DOM nodes are not accepted across the Dash boundary. */
    html?: string;
    title?: string;
    closeButton?: boolean;
    closeButtonOffsets?: [number, number];
    closeOnClick?: boolean;
    closeOnEsc?: boolean;
    maxWidth?: string;
    anchor?: L7PopupAnchor;
    offsets?: [number, number];
    stopPropagation?: boolean;
    autoPan?: boolean;
    autoClose?: boolean;
    followCursor?: boolean;
    className?: string;
    /** CSS text applied to the popup container. */
    style?: string;
}

export interface L7Popup extends L7PopupBase {
    type?: "popup";
}

export interface L7LayerPopupField {
    field: string;
    formatField?: string | FunctionProps;
    formatValue?: string | FunctionProps;
    getValue?: FunctionProps;
}

export interface L7LayerPopupItem {
    /** Stable layer id. */
    layer: string;
    fields?: Array<string | L7LayerPopupField>;
    title?: string | FunctionProps;
    customContent?: string | FunctionProps;
}

export interface L7LayerPopup extends L7PopupBase {
    type: "layerPopup";
    items: L7LayerPopupItem[];
    trigger?: "hover" | "click" | "touchend" | "touchstart";
}

export type L7PopupSpec = L7Popup | L7LayerPopup;

export interface L7ExportData {
    /** Control identifier or exportImage when id is omitted. */
    controlId: string;
    /** Exported image format. */
    imageType: "png" | "jpeg";
    /** Base64 data URL returned by L7. */
    dataUrl: string;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface L7Feature {
    /** Layer identifier. */
    layerId: string;
    /** Native feature identifier within the layer. */
    featureId: number;
    /** Original JSON feature data, without native events or instances. */
    feature: unknown;
}

export interface L7EventData {
    /** Object that emitted the event. */
    targetType: "layer" | "marker";
    /** Native event name. */
    event: string;
    /** Layer identifier for layer events. */
    layerId?: string;
    /** Marker identifier for marker events. */
    markerId?: string;
    /** Native feature identifier for layer events. */
    featureId?: number;
    /** Original JSON feature data for layer events. */
    feature?: unknown;
    /** Application data attached to marker events. */
    data?: unknown;
    /** Map coordinates at the event. */
    lngLat?: { lng: number; lat: number };
    /** Container pixel coordinates. */
    point?: { x: number; y: number };
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface L7RelayoutData {
    /** Event that produced this viewport snapshot. */
    event: "loaded" | "moveend" | "viewState" | "resize";
    /** Current center as [longitude, latitude]. */
    center: [number, number];
    /** Current zoom level. */
    zoom: number;
    /** Current camera pitch in degrees. */
    pitch: number;
    /** Current camera rotation in degrees. */
    rotation: number;
    /** Current geographic viewport bounds. */
    bounds: [[number, number], [number, number]];
    /** Current map viewport size as [width, height]. */
    size: [number, number];
    /** Current minimum zoom level. */
    minZoom: number;
    /** Current maximum zoom level. */
    maxZoom: number;
    /** Native map adapter type reported by L7. */
    mapType: string;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface L7ErrorData {
    /** Stage where the error occurred. */
    phase: "initialize" | "scene" | "layers" | "markers" | "components";
    /** Error type reported by the browser integration. */
    name: string;
    /** Sanitized error message suitable for Dash callbacks. */
    message: string;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface L7Props extends DashBaseProps {
    /** Map adapter with JSON-safe camera, bounds, interaction, authentication and provider settings. Changing map recreates the scene. Defaults to L7's built-in Map using its native defaults. */
    map?: L7Map;
    /** Declarative layers with stable ids. Data-only changes update the existing layer; configuration changes replace it. */
    layers?: L7Layer[];
    /** Native L7 markers with stable ids. Omit visual options to use the default Marker appearance. */
    markers?: L7Marker[];
    /** MarkerLayer clustering and shared marker defaults. */
    markerLayer?: L7MarkerLayerOptions;
    /** Declarative Popup and LayerPopup instances with stable ids. */
    popups?: L7PopupSpec[];
    /** JSON-safe Scene constructor options. L7 defaults apply. The wrapper owns id, map, canvas and gl; passes is omitted because native pass instances are not JSON-safe. */
    options?: L7SceneOptions;
    /** Declarative camera update applied without recreating the Scene. Scene camera setters and fitBounds map to this input. */
    viewState?: L7ViewState;
    /** Named image URLs registered before the layers are created, for icon shapes. */
    images?: Record<string, string>;
    /** Native controls as string shortcuts or typed configurations. Defaults to zoom, scale and fullscreen. An empty list hides all controls. */
    controls?: Array<L7ControlType | L7Control>;
    /** Resize when the container changes. Defaults to true; style.height defaults to 480 pixels. */
    responsive?: boolean;
    /** Latest layer click. Read-only. */
    clickData?: L7EventData | null;
    /** Latest feature hover. Read-only. */
    hoverData?: L7EventData | null;
    /** Clear hoverData when the pointer leaves a layer or the map. Defaults to false. */
    clear_on_unhover?: boolean;
    /** Currently selected features, at most one per selectable layer. Read-only. */
    selectedData?: L7Feature[];
    /** Viewport snapshot emitted after load, movement, declarative camera updates and resize. Read-only. */
    relayoutData?: L7RelayoutData | null;
    /** Latest initialization, scene, or layer error. Read-only. Use this from a Dash callback with Dash(on_error=...) for application-level feedback. */
    errorData?: L7ErrorData | null;
    /** Latest image returned by an exportImage control. Read-only. */
    exportData?: L7ExportData | null;
    /** Label overrides for zoomIn, zoomOut, fullscreen, exitFullscreen, geoLocate, exportImage, layerSwitch and mapTheme. Chinese locales default to Chinese, all others to English. */
    labels?: Record<string, string>;
}
