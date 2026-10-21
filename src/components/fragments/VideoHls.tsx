import React from "react";
import { HlsJsVideo } from "@videojs/react/media/hlsjs-video";

const VideoHls = (
    props: React.ComponentProps<typeof HlsJsVideo> & { mediaRefCallback: (element: HTMLVideoElement | null) => void }
) => {
    const { mediaRefCallback, ...rest } = props;
    return <HlsJsVideo {...rest} ref={mediaRefCallback} />;
};

export default VideoHls;
