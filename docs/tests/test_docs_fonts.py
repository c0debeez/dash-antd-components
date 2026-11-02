import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

from fontTools.ttLib import TTFont
from src.callbacks.app.preferences import register_callbacks
from src.utils.fonts import DOCS_FONT_TOKENS
from src.utils.markdown import THEME_CALLBACK_JS

DOCS_ROOT = Path(__file__).resolve().parents[1]


def test_tailwind_default_fonts_include_alibaba_and_chinese_glyphs():
    css = (DOCS_ROOT / "src/assets/css/bundle.css").read_text()
    assert re.search(r'--font-sans:\s*["\']?AlibabaSans', css)
    assert re.search(r"--font-mono:[^;]*var\(--font-sans\)", css)
    with TTFont(DOCS_ROOT / "src/assets/fonts/alibaba-sans.woff2") as font:
        cmap = font.getBestCmap()
        assert cmap is not None
        assert all(ord(character) in cmap for character in "中文代码高亮记住我")


def test_preference_changes_and_markdown_themes_keep_font_tokens():
    scripts = []
    register_callbacks(SimpleNamespace(clientside_callback=lambda script, *args, **kwargs: scripts.append(script)))
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603
        [
            node,
            "-e",
            """
const assert = require('node:assert/strict');
const {script, markdown, tokens} = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
let committing = false;
global.window = {
    ReactDOM: {flushSync: update => { committing = true; update(); committing = false; }},
    localStorage: {}, matchMedia: () => ({matches: false, addEventListener: () => {}})
};
global.document = {
    documentElement: {classList: {toggle: () => assert.ok(committing), contains: () => false}, style: {}}
};
let projected;
global.dash_clientside = {
    no_update: 'NO_UPDATE', callback_context: {triggered_id: 'markdown-theme-mode'},
    set_props: (id, props) => {
        assert.ok(committing);
        if (id === 'config-provider') projected = props;
    }
};
const project = eval(`(${script})`);
(async () => {
for (const theme of ['light', 'dark', 'system']) {
    for (const compact of [false, true]) {
        assert.deepEqual(await project({theme, compact}), Array(5).fill('NO_UPDATE'));
        const resolved = projected.theme;
        assert.equal(resolved.token.fontFamily, tokens.fontFamily);
        assert.equal(resolved.token.fontFamilyCode, tokens.fontFamilyCode);
    }
}
const markdownTheme = eval(`(${markdown})`);
for (const mode of ['light', 'dark']) {
    const [resolved] = markdownTheme(mode, 'dark', {algorithm: 'dark', token: tokens});
    assert.deepEqual(resolved.token, tokens);
}
})().catch(error => { console.error(error); process.exitCode = 1; });
""",
        ],
        input=json.dumps({"script": scripts[-1], "markdown": THEME_CALLBACK_JS, "tokens": DOCS_FONT_TOKENS}),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
