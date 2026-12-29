"""Verify that Alembic can use the generated multiple-directory example."""

import sys
from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory

from clarinet.utils.migrations import generate_alembic_ini


def test_version_locations_example(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    # Alembic applies prepend_sys_path when loading the script directory.
    monkeypatch.setattr(sys, "path", sys.path.copy())
    (tmp_path / "alembic").mkdir()
    ini = tmp_path / "alembic.ini"
    example = generate_alembic_ini(tmp_path)
    ini.write_text(
        example.replace("# version_locations =", "version_locations ="), encoding="utf-8"
    )

    config = Config(str(ini))
    assert config.get_main_option("path_separator") == "os"
    assert config.get_main_option("version_path_separator") == "os"
    scripts = ScriptDirectory.from_config(config)
    assert scripts.version_locations is not None
    assert [Path(p) for p in scripts.version_locations] == [
        tmp_path / "bar",
        tmp_path / "bat",
        Path("alembic/versions"),
    ]
