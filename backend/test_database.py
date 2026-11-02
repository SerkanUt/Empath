import sqlite3

import pytest

import database


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "t.db")
    database.init_db()


def test_init_db_is_idempotent_and_creates_indexes(db):
    database.init_db()
    with database.connection() as conn:
        names = {r[1] for r in conn.execute("SELECT * FROM sqlite_master WHERE type='index'")}
    assert {"idx_test_sessions_scene", "idx_control_sessions_scene", "idx_calibration_sessions_scene"} <= names


def test_connection_rolls_back_on_error(db):
    with pytest.raises(RuntimeError):
        with database.connection() as conn:
            conn.execute("INSERT INTO scenes (title, video_url, duration, created_at) VALUES ('x','y',1,0)")
            raise RuntimeError("boom")
    assert database.list_scenes() == []


def test_foreign_keys_are_enforced(db):
    with pytest.raises(sqlite3.IntegrityError):
        database.create_test_session(scene_id=999, samples=[], pause_events=[])


def test_round_trips(db):
    sid = database.create_scene("t", "u", 10.0)
    cid = database.create_control_session(sid, [{"emotion": "happy"}], "me")
    tid = database.create_test_session(sid, [{"timestamp": 0}], [{"timestamp": 1, "action": "seek"}], "A", {"peaks": {}})
    kid = database.create_calibration_session(sid, "A", {"peaks": {"happy": 0.5}})
    assert database.get_control_session(cid)["tags"] == [{"emotion": "happy"}]
    assert database.get_test_session(tid)["pause_events"][0]["action"] == "seek"
    assert database.get_calibration_session(kid)["calibration"]["peaks"]["happy"] == 0.5
    assert [s["id"] for s in database.list_test_sessions(sid)] == [tid]
    assert database.get_scene(999) is None and database.get_control_session(999) is None


def test_delete_scene_removes_everything(db):
    sid = database.create_scene("t", "u", 10.0)
    cid = database.create_control_session(sid, [])
    tid = database.create_test_session(sid, [], [])
    database.create_calibration_session(sid, "A", {})
    database.save_score_result(tid, cid, {"x": 1})
    assert database.delete_scene(sid) is True
    assert database.list_calibration_sessions(sid) == []
    assert database.delete_scene(sid) is False
