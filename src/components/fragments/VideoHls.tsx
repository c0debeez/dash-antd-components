import React from "react";
import { HlsJsVideo } from "@videojs/react/media/hlsjs-video";
import { HLS_MIME_TYPE } from "./videoSource";

const VideoHls = (
    props: React.ComponentProps<typeof HlsJsVideo> & { mediaRefCallback: (element: HTMLVideoElement | null) => void }
) => {
    const { mediaRefCallback, src, ...rest } = props;
    const source = React.useMemo(() => (src ? { src, type: HLS_MIME_TYPE } : null), [src]);
    return <HlsJsVideo {...rest} source={source} ref={mediaRefCallback} />;
};

export default VideoHls;
