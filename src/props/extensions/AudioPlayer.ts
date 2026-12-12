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
    /** Audio playlist. Overrides src when nonempty. */
    playlist?: AudioTrack[];
    /** Active playlist ID. Updated on track changes. Overrides initialTrackId. */
    trackId?: string;
    /** Show track buttons for playlists with multiple entries. Defaults to true. */
    showPlaylist?: boolean;
    /** Initial track ID; defaults to the first playlist item. */
    initialTrackId?: string;
}
