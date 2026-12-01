import json

import pytest

from guarida import scheduler


@pytest.fixture
def env(tmp_path, monkeypatch):
    cal = tmp_path / "calendar.json"
    cal.write_text(json.dumps([{"date": "2026-12-05", "caption": "hola", "slides": ["a.jpg"]}]), encoding="utf-8")
    monkeypatch.setattr(scheduler, "CAL", cal)
    monkeypatch.setattr(scheduler, "STATE", tmp_path / "state.json")
    monkeypatch.setattr(scheduler, "APPROVALS", tmp_path / "approvals")
    monkeypatch.setattr(scheduler.quality, "validate", lambda *a, **k: [])
    return tmp_path


def test_validation_errors_block_publishing(env, monkeypatch):
    monkeypatch.setattr(scheduler.quality, "validate", lambda *a, **k: [("error", "precio desactualizado")])
    monkeypatch.setattr(scheduler, "load_env", lambda: {})
    assert scheduler.main(["--date", "2026-12-05"]) == 1
    assert not (env / "state.json").exists()


def test_no_entry_for_date_is_ok(env):
    assert scheduler.main(["--date", "2026-12-06"]) == 0


def test_dry_run_publishes_nothing_and_saves_nothing(env):
    assert scheduler.main(["--date", "2026-12-05", "--dry-run"]) == 0
    assert not (env / "state.json").exists()


def test_already_done_is_skipped(env):
    (env / "state.json").write_text(json.dumps({"2026-12-05": {"done": True, "id": "1"}}), encoding="utf-8")
    assert scheduler.main(["--date", "2026-12-05"]) == 0


def test_require_approval_blocks_until_approved(env, monkeypatch):
    monkeypatch.setattr(scheduler, "load_env", lambda: {})
    assert scheduler.main(["--date", "2026-12-05", "--require-approval"]) == 2
    scheduler.main(["--approve", "2026-12-05"])
    assert scheduler.is_approved("2026-12-05")


def test_slide_url_uses_repo_raw_url_in_github_actions(monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", "o/r")
    monkeypatch.setenv("GITHUB_SHA", "abc123")
    assert scheduler.slide_url("data\\calendar\\2026-12-05\\slide_1.jpg", "2026-12-05", 1) == \
        "https://raw.githubusercontent.com/o/r/abc123/data/calendar/2026-12-05/slide_1.jpg"


def test_token_days_left_without_env_file_and_credentials_is_infinite(monkeypatch, tmp_path):
    monkeypatch.setattr(scheduler, "ROOT", tmp_path)
    assert scheduler.token_days_left({}) == float("inf")


def test_retry_backs_off_then_succeeds(monkeypatch):
    monkeypatch.setattr(scheduler.time, "sleep", lambda s: None)
    calls = []

    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise RuntimeError("500")
        return "ok"

    assert scheduler.retry(flaky) == "ok"


def test_retry_does_not_retry_auth_errors(monkeypatch):
    monkeypatch.setattr(scheduler.time, "sleep", lambda s: None)
    calls = []

    def bad():
        calls.append(1)
        raise RuntimeError('400: {"error": {"code": 190, "type": "OAuthException"}}')

    with pytest.raises(RuntimeError):
        scheduler.retry(bad)
    assert len(calls) == 1


def test_auth_detection_ignores_unrelated_190():
    assert not scheduler.is_auth_error(RuntimeError('500: {"fbtrace_id": "A1901x", "id": "190234"}'))


def test_token_that_never_expires_has_infinite_days(monkeypatch):
    monkeypatch.setattr(scheduler, "token_expiry", lambda env: scheduler.NEVER)
    assert scheduler.token_days_left({}) == float("inf")
