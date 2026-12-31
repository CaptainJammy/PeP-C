import json
import pytest

from src.managers import connection_manager

@pytest.fixture
def sample_config():
     return {
        "connections": [
            {
                "pc_name": "Black_Box",
                "host": "192.168.1.201",
                "port": 8765
            },
            {
                "pc_name": "Test_PC",
                "host": "192.168.1.202",
                "port": 9000
            }
        ],
        "active_connection": "Black_Box"
    }


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    path = tmp_path / "connections.json"
    monkeypatch.setattr(connection_manager, "CONFIG_FILE", path)
    return path


def test_load_connections(config_file, sample_config):
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.load_connections()

    assert result == sample_config


def test_load_missing_file(config_file):
    result = connection_manager.load_connections()

    assert result == {
        "connections": [],
        "active_connection": None
    }


def test_load_invalid_json(config_file):
    config_file.write_text("{invalid json")

    result = connection_manager.load_connections()

    assert result["connections"] == []
    assert result["active_connection"] is None


def test_load_invalid_port(config_file, sample_config):
    sample_config["connections"][0]["port"] = 70000
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.load_connections()

    assert result["connections"] == []


def test_load_duplicate_names(config_file, sample_config):
    sample_config["connections"].append(sample_config["connections"][0].copy())
    
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.load_connections()

    assert result["connections"] == []


def test_save_connections(config_file, sample_config):
    result = connection_manager.save_connections(sample_config)

    assert result is True
    assert json.loads(config_file.read_text()) == sample_config


def test_get_active_connection(config_file, sample_config):
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.get_active_connection()

    assert result == sample_config["connections"][0]


def test_set_active_connection(config_file, sample_config):
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.set_active_connection("Test_PC")

    assert result is True

    saved_config = json.loads(config_file.read_text())
    assert saved_config["active_connection"] == "Test_PC"


def test_set_nonexistent_connection(config_file, sample_config):
    config_file.write_text(json.dumps(sample_config))

    result = connection_manager.set_active_connection("Unknown_PC")

    assert result is False

    saved_config = json.loads(config_file.read_text())
    assert saved_config["active_connection"] == "Black_Box"