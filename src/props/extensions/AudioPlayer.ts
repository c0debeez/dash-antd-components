import type { MediaBaseProps } from "./media";

export interface AudioTrack {
    /** Stable ID used to select this track. */
    id: string;
    /** Audio URL. */
    src: string;
    /** Display title. */
    title?: string;
    /** Display artist. */
    artist?: string;
    /** Artwork URL. */
    cover?: string;
}

export interface AudioPlayerProps extends MediaBaseProps {
    /** Nonempty audio playlist. */
    playlist: AudioTrack[];
    /** Initial track ID; defaults to the first playlist item. */
    initialTrackId?: string;
}
