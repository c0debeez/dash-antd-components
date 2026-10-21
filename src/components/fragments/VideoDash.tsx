import React from "react";
import { DashVideo } from "@videojs/react/media/dash-video";
import type { VideoHTMLAttributes } from "react";

const VideoDash = (
    props: VideoHTMLAttributes<HTMLVideoElement> & { mediaRefCallback: (element: HTMLVideoElement | null) => void }
) => {
    const { mediaRefCallback, ...rest } = props;
    return <DashVideo {...rest} ref={mediaRefCallback} />;
};

export default VideoDash;
