"""Public media component and lazy engine contracts."""

from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).parents[1]


def test_media_components_are_json_safe_python_exports():
    audio = dac.AudioPlayer(playlist=[{"id": "a", "src": "/audio.mp3"}], command={"seq": 1, "action": "play"})
    video = dac.VideoPlayer(source={"type": "mp4", "src": "/video.mp4"}, events=["play", "ended"])

    assert {"AudioPlayer", "VideoPlayer"} <= set(dac.__all__)
    assert audio.to_plotly_json()["props"]["command"] == {"seq": 1, "action": "play"}
    assert video.to_plotly_json()["props"]["source"]["type"] == "mp4"


def test_media_engines_are_registered_as_separate_lazy_chunks():
    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    for name in (
        "async-audio-player.js",
        "async-video-player.js",
        "async-media-shared.js",
        "async-video-hls.js",
        "async-video-dash.js",
    ):
        assert resources[name]["async"] == "lazy"
        assert (ROOT / "dash_antd_components" / name).is_file()

    audio_source = (ROOT / "src/components/fragments/AudioPlayer.tsx").read_text(encoding="utf-8")
    video_source = (ROOT / "src/components/fragments/VideoPlayer.tsx").read_text(encoding="utf-8")
    assert "VideoHls" not in audio_source and "VideoDash" not in audio_source
    assert 'webpackChunkName: "async-video-hls"' in video_source
    assert 'webpackChunkName: "async-video-dash"' in video_source
    for name in ("async-audio-player.js", "async-video-player.js"):
        assert "media-skin" in (ROOT / "dash_antd_components" / name).read_text(encoding="utf-8")


def test_media_docs_have_separate_pages_and_demos():
    from docs.src.layouts.registry import page_demos
    from docs.src.utils.catalog import PAGES_BY_KEY

    for name in ("audio-player", "video-player"):
        assert name in PAGES_BY_KEY
        assert len(page_demos(name)) == 2
