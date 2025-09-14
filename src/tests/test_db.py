import os
from pathlib import Path
import pytest
from src.main import db

# Use an in-memory database for testing
TEST_DB_FILE = ":memory:"


@pytest.fixture(autouse=True)
def setup_teardown_db():
    # Monkeypatch the DB_FILE path for the duration of the tests
    original_db_file = db.DB_FILE
    db.DB_FILE = TEST_DB_FILE

    # Setup: Initialize a clean in-memory DB for each test
    db.initialize_db()
    yield
    # Teardown: not needed for in-memory DB
    db.DB_FILE = original_db_file


def test_get_or_create_user_new():
    user_data = db.get_or_create_user("new_user")
    assert user_data["user"]["username"] == "new_user"
    assert user_data["progress"]["total_points"] == 0
    assert user_data["progress"]["level"] == 1


def test_get_or_create_user_existing():
    db.get_or_create_user("existing_user")
    user_data = db.get_or_create_user("existing_user")
    assert user_data["user"]["username"] == "existing_user"


def test_update_and_log():
    user_data = db.get_or_create_user("log_user")
    user_id = user_data["user"]["id"]

    db.update_user_progress(user_id, 100, 5, 2)
    db.log_interaction(user_id, 'de', 'Say Hello', 'hallo', '["hallo"]', True, 10)

    conn = db.get_db_connection()
    progress = conn.execute("SELECT * FROM progress WHERE user_id = ?", (user_id,)).fetchone()
    interaction = conn.execute("SELECT * FROM interactions WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()

    assert progress['total_points'] == 100
    assert progress['level'] == 2
    assert interaction['is_correct'] == 1
    assert interaction['points_delta'] == 10