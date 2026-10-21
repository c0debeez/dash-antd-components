import React from "react";
import VideoPlayerImpl from "../../VideoPlayer";
import type { VideoPlayerProps } from "props/extensions/VideoPlayer";

const VideoPlayer = (props: VideoPlayerProps) => <VideoPlayerImpl {...props} />;

export default VideoPlayer;
