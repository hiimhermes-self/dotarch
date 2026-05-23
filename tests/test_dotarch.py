import tempfile
from pathlib import Path
from dotarch.__main__ import load_profile, save_profile, link_dotfiles, ensure_dirs, __version__


def test_version():
    assert __version__ == "0.1.0"


def test_load_save_profile():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d, "profiles")
        path.mkdir()
        # monkeypatch dirs temporarily by setting module globals... not ideal but works
        import dotarch.__main__ as m
        old_dir = m.PROFILES_DIR
        m.PROFILES_DIR = path
        try:
            data = {"links": {"a": "b"}, "secrets": [], "hooks": {"pre": [], "post": []}}
            save_profile("test", data)
            loaded = load_profile("test")
            assert loaded["links"]["a"] == "b"
        finally:
            m.PROFILES_DIR = old_dir


def test_link_dotfiles(tmp_path):
    src = tmp_path / "repo" / ".bashrc"
    src.parent.mkdir()
    src.write_text("alias x='y'\n")
    dst = tmp_path / "home" / ".bashrc"
    profile = {"links": {str(src.relative_to(tmp_path / "repo")): str(dst)}}
    link_dotfiles(profile, str(tmp_path / "repo"))
    assert dst.exists()
    assert dst.is_symlink()
