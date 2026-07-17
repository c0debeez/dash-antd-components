import os
import shutil

chrome = shutil.which("google-chrome") or shutil.which("chromium-browser")
if chrome:
    os.environ.setdefault("DASH_TEST_CHROMEPATH", chrome)
