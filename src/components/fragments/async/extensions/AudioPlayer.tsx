import React from "react";
import AudioPlayerImpl from "../../AudioPlayer";
import type { AudioPlayerProps } from "props/extensions/AudioPlayer";

const AudioPlayer = (props: AudioPlayerProps) => <AudioPlayerImpl {...props} />;

export default AudioPlayer;
