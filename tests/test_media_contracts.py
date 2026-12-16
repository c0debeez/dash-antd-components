"""Public media component and lazy engine contracts."""

import json
import re
import subprocess
from pathlib import Path

import dash_antd_components as dac

ROOT = Path(__file__).parents[1]


def test_media_components_are_json_safe_python_exports():
    audio = dac.Audio(playlist=[{"id": "a", "src": "/audio.mp3"}], command={"seq": 1, "action": "play"})
    video = dac.Video(src="/live", sourceType="hls", sourceKey="stream", events=["play", "ended"])

    assert {"Audio", "Video"} <= set(dac.__all__)
    assert audio.to_plotly_json()["props"]["command"] == {"seq": 1, "action": "play"}
    assert video.to_plotly_json()["props"]["sourceType"] == "hls"
    assert "source" not in video.available_properties


def test_video_compound_layout_and_sources():
    video = dac.Video(
        [
            dac.VideoOverlay("HD", position="topRight"),
            dac.VideoPoster("Preview"),
            dac.VideoLoading(),
            dac.VideoControls(
                [
                    dac.VideoPlayButton(),
                    dac.VideoSkipButton(),
                    dac.VideoTimeline(),
                    dac.VideoTimeDisplay(),
                    dac.VideoMuteButton(),
                    dac.VideoVolumeSlider(),
                    dac.VideoSpeedControl(),
                    dac.VideoCaptionsButton(),
                    dac.VideoFullscreenButton(),
                    dac.VideoPiPButton(),
                ]
            ),
        ],
        sources=[{"src": "/movie.mp4", "type": "video/mp4"}],
        tracks=[{"src": "/en.vtt", "srcLang": "en", "label": "English"}],
        captionLanguage="en",
        shortcuts={"togglePlay": ["space", "k"], "end": False},
        variant="floating",
        classNames={"controls": "custom-controls"},
    )
    props = video.to_plotly_json()["props"]
    assert props["sources"][0]["src"] == "/movie.mp4"
    assert props["children"][-1].children[-1]._type == "VideoPiPButton"
    assert not hasattr(dac, "VideoPlayer")


def test_audio_compound_layout_and_sources():
    assert "AudioPlayer" not in dac.__all__
    track = {"id": "a", "src": "/song.mp3", "peaksUrl": "/song.json"}
    options = dict(playlist=[track], repeat="all", autoAdvance=True, shuffle=True, mediaSession=True)
    props = dac.Audio(**options).to_plotly_json()["props"]
    assert all(props[key] == value for key, value in options.items())
    wave = dac.AudioWaveform(peaksUrl="/song.json", maxDecodeDuration=0)
    assert wave.peaksUrl == track["peaksUrl"] and wave.maxDecodeDuration == 0
    player = dac.Audio(
        [
            dac.AudioWaveform(peaks=[0.1, 0.6]),
            dac.AudioSpectrum(fftSize=512),
            dac.AudioControls([dac.AudioPlayButton(), dac.AudioTimeline()]),
        ],
        sources=[{"src": "/file.mp3", "type": "audio/mpeg"}],
        styles={"root": {"padding": 12}},
        variant="floating",
        size="small",
    )
    assert player.children[2].children[1]._type == "AudioTimeline"
    assert player.styles["root"]["padding"] == 12


def test_media_file_shorthand_and_declarative_controls():
    for player in (dac.Audio, dac.Video):
        media = player(src="/file", playing=False, volume=0.25, muted=True, playbackRate=1.25, controls=False, events=[])
        assert media.to_plotly_json()["props"] == {
            "children": None,
            "src": "/file",
            "playing": False,
            "volume": 0.25,
            "muted": True,
            "playbackRate": 1.25,
            "controls": False,
            "events": [],
        }
        assert {"duration", "ended", "currentTime"} <= set(player()._prop_names)
        assert player(persistence=True).to_plotly_json()["props"]["persistence"] is True
    audio = dac.Audio(playlist=[{"id": "a", "src": "/file"}], trackId="a", showPlaylist=False)
    assert audio.to_plotly_json()["props"]["trackId"] == "a"


def test_media_engines_are_registered_as_separate_lazy_chunks():
    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    for name in (
        "async-audio.js",
        "async-audio-visualizer.js",
        "async-video.js",
        "async-media-shared.js",
        "async-video-hls.js",
    ):
        assert resources[name]["async"] == "lazy"
        assert (ROOT / "dash_antd_components" / name).is_file()

    audio_source = (ROOT / "src/components/fragments/Audio.tsx").read_text(encoding="utf-8")
    video_source = (ROOT / "src/components/fragments/Video.tsx").read_text(encoding="utf-8")
    assert "VideoHls" not in audio_source and "VideoDash" not in audio_source
    assert "<video" in video_source and "useHlsSource" in video_source
    hls_source = (ROOT / "src/components/fragments/useHlsSource.ts").read_text(encoding="utf-8")
    assert 'webpackChunkName: "async-video-hls"' in hls_source
    assert "async-video-dash.js" not in resources
    assert not (ROOT / "dash_antd_components/async-video-dash.js").exists()
    assert "async-video-player.js" not in resources
    assert "createMediaElementSource" not in (ROOT / "dash_antd_components/async-video.js").read_text(encoding="utf-8")
    assert "createMediaElementSource" not in (ROOT / "dash_antd_components/async-audio.js").read_text(encoding="utf-8")
    assert "createMediaElementSource" in (ROOT / "dash_antd_components/async-audio-visualizer.js").read_text(encoding="utf-8")


def test_video_source_detection():
    subprocess.run(["node", str(ROOT / "tests/js/video-source.cjs")], cwd=ROOT, check=True)


def test_media_controls_follow_config_provider_locale():
    result = subprocess.run(
        ["node", str(ROOT / "tests/js/media-locale.cjs")],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr

    for name in ("Audio", "Video"):
        source = (ROOT / f"src/components/fragments/{name}.tsx").read_text(encoding="utf-8")
        assert "useMediaLocale(lang)" in source
        assert f"<{name.lower()}" in source and "@videojs/" not in source
    assert "@videojs/" not in (ROOT / "src/components/fragments/mediaLocale.ts").read_text()


def test_native_media_uses_antd_locale_chunks_registered_for_dash():
    antd_loader = (ROOT / "src/utils/localeLoaders.ts").read_text(encoding="utf-8")
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert not any(name.startswith("@videojs/") for name in package["dependencies"])
    assert "hls.js" in package["dependencies"]
    antd_chunks = re.findall(r'webpackChunkName: "([^"]+)"', antd_loader)
    antd_names = set(antd_chunks)
    antd_imports = re.findall(
        r'^\s*([a-z]+_[A-Z]+): \(\) =>\s*loadLocale\(\s*import\(/\* webpackChunkName: "([^"]+)" \*/',
        antd_loader,
        flags=re.MULTILINE,
    )
    assert len(antd_imports) == 71
    expected_chunks = {f"async-locale-{locale.split('_')[0]}" for locale, _ in antd_imports}
    assert all(chunk == f"async-locale-{language}" for locale, chunk in antd_imports for language in [locale.split("_")[0]])
    assert antd_names == expected_chunks
    assert "async-locale-other" not in antd_names
    assert all(first == second for first, second in zip(antd_chunks[::2], antd_chunks[1::2], strict=True))

    resources = {resource.get("relative_package_path"): resource for resource in dac._js_dist}
    locale_chunks = list((ROOT / "dash_antd_components").glob("async-locale-*.js"))
    assert {chunk.name for chunk in locale_chunks} == {f"{name}.js" for name in antd_names}
    assert not list((ROOT / "dash_antd_components").glob("async-media-locale-*.js"))
    assert all(resources[chunk.name]["async"] == "lazy" for chunk in locale_chunks)
    assert not any(
        re.fullmatch(r"async-[0-9a-f]{12}\.js", chunk.name) for chunk in (ROOT / "dash_antd_components").glob("async-*.js")
    )


def test_locale_chunk_measurement_reports_merged_lazy_assets():
    result = subprocess.run(
        ["node", str(ROOT / "scripts/measure-locale-chunks.mjs"), "--json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    current = json.loads(result.stdout)["current"]
    antd_loader = (ROOT / "src/utils/localeLoaders.ts").read_text(encoding="utf-8")
    expected_chunks = set(re.findall(r'webpackChunkName: "(async-locale-[^"]+)"', antd_loader))
    assert current["antDesign"]["count"] == len(expected_chunks)
    assert current["media"]["count"] == 0
    assert current["total"]["count"] == current["antDesign"]["count"] + current["media"]["count"]
