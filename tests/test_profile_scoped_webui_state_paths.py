"""Regression tests for profile-scoped WebUI state paths in api.models."""

from pathlib import Path


def test_profile_scoped_webui_state_paths(monkeypatch, tmp_path):
    import api.models as models
    import api.profiles as profiles

    default_sessions = tmp_path / "default-sessions"
    default_sessions.mkdir(parents=True)
    default_projects = tmp_path / "default-projects.json"

    monkeypatch.setattr(models, "SESSION_DIR", default_sessions)
    monkeypatch.setattr(models, "PROJECTS_FILE", default_projects)

    active_profile = "research"
    profile_home = tmp_path / "profiles" / active_profile

    monkeypatch.setattr(profiles, "get_active_profile_name", lambda: active_profile)
    monkeypatch.setattr(profiles, "get_hermes_home_for_profile", lambda name: str(profile_home))
    monkeypatch.setattr(profiles, "_is_root_profile", lambda name: False)

    sessions_dir = models.session_dir_for_active_profile()
    index_file = models.session_index_file_for_active_profile()
    projects_file = models.projects_file_for_active_profile()

    assert sessions_dir == profile_home / "webui_state" / "sessions"
    assert sessions_dir.exists(), "session dir should be created on demand"
    assert index_file == profile_home / "webui_state" / "sessions" / "_index.json"
    assert projects_file == profile_home / "webui_state" / "projects.json"
    assert projects_file.parent.exists(), "projects dir should be created on demand"


def test_root_profile_uses_legacy_state_paths(monkeypatch, tmp_path):
    import api.models as models
    import api.profiles as profiles

    default_sessions = tmp_path / "default-sessions"
    default_sessions.mkdir(parents=True)
    default_projects = tmp_path / "default-projects.json"

    monkeypatch.setattr(models, "SESSION_DIR", default_sessions)
    monkeypatch.setattr(models, "PROJECTS_FILE", default_projects)

    monkeypatch.setattr(profiles, "get_active_profile_name", lambda: "kinni")
    monkeypatch.setattr(profiles, "get_hermes_home_for_profile", lambda name: str(tmp_path / "ignored"))
    monkeypatch.setattr(profiles, "_is_root_profile", lambda name: True)

    assert models.session_dir_for_active_profile() == default_sessions
    assert models.session_index_file_for_active_profile() == default_sessions / "_index.json"
    assert models.projects_file_for_active_profile() == default_projects
