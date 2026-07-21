from pathlib import Path
from trace_log import append_trace_entry, load_trace_log


def test_append_trace_entry_writes_json_log(tmp_path: Path)-> None:
    log_path= tmp_path / "run_log.json"

    saved_path= append_trace_entry(
        {"user_input": "hello", "reply": "hi"},
        log_path,
    )

    assert saved_path == log_path
    data= load_trace_log(log_path)
    assert len(data) == 1
    assert data[0]["user_input"] == "hello"
    assert data[0]["reply"] == "hi"
    assert "timestamp" in data[0]
