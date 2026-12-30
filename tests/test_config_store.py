import json

import pytest

from configurations.store import ConfigStore
from scripts.import_configs import ConfigImporter


def test_external_configuration_works_for_read_and_import(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("LATTICE_CONFIG_DIR", str(tmp_path))
    monkeypatch.delenv("MONGO_URL", raising=False)
    store = ConfigStore()
    path = tmp_path / "auth" / "agent" / "config.json"
    path.parent.mkdir(parents=True)
    config = {"value": "private-test-value"}
    path.write_text(json.dumps(config), encoding="utf-8")
    assert store.read("auth_agent") == config
    monkeypatch.setenv("MONGO_URL", "mongodb://unused")
    entries = {}
    monkeypatch.setattr(store, "load", entries.copy)
    monkeypatch.setattr(store, "save", entries.__setitem__)
    assert ConfigImporter(store).run(overwrite=False, remove_files=False) == 0
    assert entries == {"auth_agent": config}
    assert path.exists()
    output = capsys.readouterr().out
    assert "auth/agent/config.json" in output
    assert "private-test-value" not in output


def test_explicit_missing_or_ambiguous_config_fails(tmp_path, monkeypatch):
    monkeypatch.delenv("MONGO_URL", raising=False)
    monkeypatch.setenv("LATTICE_CONFIG_DIR", str(tmp_path / "absent"))
    with pytest.raises(RuntimeError, match="LATTICE_CONFIG_DIR"):
        ConfigStore().read("auth_agent", default={})
    monkeypatch.setenv("LATTICE_CONFIG_DIR", str(tmp_path))
    (tmp_path / "auth").mkdir()
    (tmp_path / "auth" / "agent.json").write_text("{}")
    (tmp_path / "auth_agent.json").write_text("{}")
    with pytest.raises(RuntimeError, match="same config type"):
        ConfigStore().read("auth_agent")
