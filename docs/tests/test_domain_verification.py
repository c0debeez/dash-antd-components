"""Root verification files stay public without entering version control."""

import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from src.extensions import domain_verification

from src import create_app


@pytest.fixture
def public_dir(tmp_path, monkeypatch):
    directory = tmp_path / "public"
    directory.mkdir()
    monkeypatch.setattr(domain_verification, "PUBLIC_DIR", directory)
    return directory


def test_verification_precedes_dash_and_preserves_bytes(public_dir):
    content = b"provider-verification\r\n"
    (public_dir / "WW_verify_example.txt").write_bytes(content)
    app = create_app({"TESTING": True, "DEV_TOOLS": False})
    with TestClient(app) as client:
        response = client.get("/WW_verify_example.txt", follow_redirects=False)
        assert response.status_code == 200
        assert response.content == content
        assert response.headers["content-type"] == "text/plain; charset=utf-8"
        assert response.headers["x-content-type-options"] == "nosniff"
        assert "content-disposition" not in response.headers
        head = client.head("/WW_verify_example.txt")
        assert head.status_code == 200
        assert head.content == b""
        assert head.headers["content-length"] == str(len(content))
        assert client.get("/WW_verify_missing.txt").status_code == 404
        assert client.get("/components/button").status_code == 200
        assert "WW_verify_example" not in str(app.openapi())


def test_only_explicit_root_txt_files_are_registered(public_dir):
    (public_dir / "other_provider.txt").write_bytes(b"another-provider")
    (public_dir / ".env.txt").write_text("secret")
    (public_dir / "private.env").write_text("secret")
    (public_dir / "bad{name}.txt").write_text("invalid")
    (public_dir / "nested").mkdir()
    (public_dir / "nested/hidden.txt").write_text("nested")
    secret = public_dir.parent / "secret.txt"
    secret.write_text("secret")
    (public_dir / "linked.txt").symlink_to(secret)
    app = FastAPI()
    domain_verification.register_domain_verification(app)
    with TestClient(app) as client:
        assert client.get("/other_provider.txt").content == b"another-provider"
        for path in ("/.env.txt", "/private.env", "/nested/hidden.txt", "/linked.txt", "/%2e%2e/secret.txt"):
            assert client.get(path).status_code == 404
        assert client.post("/other_provider.txt").status_code == 405
    assert "/bad{name}.txt" not in {getattr(route, "path", None) for route in app.routes}


def test_removed_or_replaced_file_is_not_served(public_dir):
    path = public_dir / "verify.txt"
    path.write_bytes(b"verification")
    app = FastAPI()
    domain_verification.register_domain_verification(app)
    with TestClient(app) as client:
        path.unlink()
        assert client.get("/verify.txt").status_code == 404
        secret = public_dir.parent / "secret.txt"
        secret.write_bytes(b"secret")
        path.symlink_to(secret)
        assert client.get("/verify.txt").status_code == 404


def test_absent_public_directory_is_optional(public_dir):
    public_dir.rmdir()
    app = FastAPI()
    domain_verification.register_domain_verification(app)
    assert TestClient(app).get("/verify.txt").status_code == 404


def test_verification_cannot_override_existing_routes(public_dir):
    (public_dir / "robots.txt").write_text("unexpected")
    app = FastAPI()
    app.add_api_route("/robots.txt", lambda: "existing")
    with pytest.raises(ValueError, match="conflicts"):
        domain_verification.register_domain_verification(app)


def test_git_ignores_verification_but_tracks_deployment_policy():
    root = Path(__file__).resolve().parents[2]
    git = shutil.which("git")
    assert git is not None
    result = subprocess.run(  # noqa: S603 - Resolved Git executable with fixed, read-only arguments.
        [git, "check-ignore", "--no-index", "docs/public/WW_verify_example.txt", "docs/.vercelignore"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.splitlines() == ["docs/public/WW_verify_example.txt"]
    policy = (root / "docs/.vercelignore").read_text()
    assert "!public/*.txt" in policy.splitlines()
    assert {".env", ".env.*"} <= set(policy.splitlines())
