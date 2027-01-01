from devlab.engine.checks import CheckItem, CheckResult
from devlab.db import ProgressStore


def test_progress_lifecycle(tmp_path):
    store = ProgressStore(tmp_path / "p.sqlite3")
    assert store.get("lab")["status"] == "not_started"

    store.mark_started("lab")
    assert store.get("lab")["status"] == "in_progress"

    store.record_check("lab", CheckResult(passed=False, checks=[CheckItem("A", False)]))
    row = store.get("lab")
    assert row["status"] == "in_progress" and row["attempts"] == 1
    assert row["last_result"]["checks"][0]["name"] == "A"

    store.record_check("lab", CheckResult(passed=True, checks=[CheckItem("A", True)]))
    row = store.get("lab")
    assert row["status"] == "completed" and row["attempts"] == 2 and row["completed_at"]

    # A later failed attempt (e.g. after Reset) must not un-complete the lab.
    store.record_check("lab", CheckResult(passed=False, checks=[CheckItem("A", False)]))
    store.mark_started("lab")
    assert store.get("lab")["status"] == "completed"
    assert set(store.all()) == {"lab"}


def test_topic_progress_lifecycle(tmp_path):
    store = ProgressStore(tmp_path / "p.sqlite3")
    assert store.get_topic("docker-compose") == "todo"
    assert store.all_topics() == {}

    store.set_topic("docker-compose", "learning")
    assert store.get_topic("docker-compose") == "learning"

    store.set_topic("docker-compose", "done")
    assert store.get_topic("docker-compose") == "done"
    assert store.all_topics() == {"docker-compose": "done"}

    store.set_topic("docker-compose", "todo")
    assert store.get_topic("docker-compose") == "todo"
    assert store.all_topics() == {}
