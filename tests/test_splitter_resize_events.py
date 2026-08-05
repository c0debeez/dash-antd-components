from pathlib import Path


SPLITTER_FRAGMENT = Path("src/components/fragments/Splitter.tsx").read_text(encoding="utf-8")


def test_splitter_only_increments_resize_count_when_resize_ends():
    on_resize = SPLITTER_FRAGMENT.split("const onResize =", 1)[1].split("const onResizeEnd", 1)[0]
    on_resize_end = SPLITTER_FRAGMENT.split("const onResizeEnd", 1)[1].split("const onCollapse", 1)[0]

    assert "eventCounts.current.resizes += 1" not in on_resize
    assert "eventCounts.current.resizes += 1" in on_resize_end
    assert "n_resizes: eventCounts.current.resizes" in on_resize_end
