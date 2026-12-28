import json

from src.managers import settings_manager

def test_load_settings_creates_default_file(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE", settings_file)

    settings = settings_manager.load_settings()

    assert settings == settings_manager.DEFAULT_SETTINGS
    assert settings_file.exists()

    with open(settings_file, "r", encoding="utf-8") as file:
        saved_settings = json.load(file)

    assert saved_settings == settings_manager.DEFAULT_SETTINGS

def test_load_settings_reads_existing_file(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE", settings_file)

    custom_settings = settings_manager.DEFAULT_SETTINGS.copy()
    custom_settings["wake_on_touch"] = False
    custom_settings["screen_timeout"] = "10 minutes"

    with open(settings_file, "w", encoding="utf-8") as file:
        json.dump(custom_settings, file)

    settings = settings_manager.load_settings()

    assert settings == custom_settings
    assert settings["wake_on_touch"] is False
    assert settings["screen_timeout"] == "10 minutes"

def test_load_settings_replaces_invalid_values(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE", settings_file)

    invalid_settings = {
        "wake_on_touch": "yes",
        "screen_timeout": "30 minutes",
        "auto_reconnect": 1,
        "default_home_screen": "Settings"
    }

    with open(settings_file, "w", encoding="utf-8") as file:
        json.dump(invalid_settings, file)

    settings = settings_manager.load_settings()

    assert settings["wake_on_touch"] == settings_manager.DEFAULT_SETTINGS["wake_on_touch"]
    assert settings["screen_timeout"] == settings_manager.DEFAULT_SETTINGS["screen_timeout"]
    assert settings["auto_reconnect"] == settings_manager.DEFAULT_SETTINGS["auto_reconnect"]
    assert settings["default_home_screen"] == settings_manager.DEFAULT_SETTINGS["default_home_screen"]

def test_save_settings_persists_values(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE", settings_file)

    custom_settings = settings_manager.DEFAULT_SETTINGS.copy()
    custom_settings["auto_reconnect"] = False
    custom_settings["startup_delay"] = "10 seconds"

    settings_manager.save_settings(custom_settings)
    loaded_settings = settings_manager.load_settings()

    assert loaded_settings == custom_settings
    assert settings_file.exists()

def test_load_settings_fills_missing_values(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setattr(settings_manager, "SETTINGS_FILE", settings_file)

    partial_settings = {
        "wake_on_touch": False,
        "screen_timeout": "10 minutes"
    }

    with open(settings_file, "w", encoding="utf-8") as file:
        json.dump(partial_settings, file)

    settings = settings_manager.load_settings()

    assert settings["wake_on_touch"] is False
    assert settings["screen_timeout"] == "10 minutes"

    for key, default in settings_manager.DEFAULT_SETTINGS.items():
        if key not in partial_settings:
            assert settings[key] == default