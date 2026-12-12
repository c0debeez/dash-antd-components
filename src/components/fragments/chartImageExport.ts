import type { Canvas } from "@antv/g";

export const rasterizeChart = (source: Canvas, pixelRatio: number, mimeType: string, quality: number) => {
    const config = source.getConfig();
    const { width, height } = config;
    const service = source.getContextService();
    const bitmap = service.getDomElement();
    if (!width || !height || !(bitmap instanceof HTMLCanvasElement)) {
        throw new Error("G2 canvas has no rendered image.");
    }

    const nativeRatio = service.getDPR();
    const camera = source.getCamera();
    const transform = new Float32Array(camera.getWorldTransform());
    const zoom = camera.getZoom();
    const renderAt = (ratio: number) => {
        source.devicePixelRatio = ratio;
        config.devicePixelRatio = ratio;
        source.resize(width, height);
        camera.setMatrix(new Float32Array(transform)).setZoom(zoom);
        source.render();
    };

    // Re-rasterize the existing scene at the requested DPR and restore it before the next browser paint.
    try {
        if (pixelRatio !== 1) renderAt(nativeRatio * pixelRatio);
        if (mimeType !== "image/jpeg") return bitmap.toDataURL(mimeType, quality);

        const opaque = document.createElement("canvas");
        opaque.width = bitmap.width;
        opaque.height = bitmap.height;
        const context = opaque.getContext("2d");
        if (!context) throw new Error("Cannot create the JPEG export canvas.");
        context.fillStyle = "#ffffff";
        context.fillRect(0, 0, opaque.width, opaque.height);
        context.drawImage(bitmap, 0, 0);
        return opaque.toDataURL(mimeType, quality);
    } finally {
        if (pixelRatio !== 1) renderAt(nativeRatio);
    }
};
