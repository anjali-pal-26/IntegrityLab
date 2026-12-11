import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fim.baseline import build_snapshot
from fim.hasher import hash_file
from fim.scanner import compare, severity_for


def test_same_content_same_hash(tmp_path):
    a, b = tmp_path / "a.txt", tmp_path / "b.txt"
    a.write_text("hello")
    b.write_text("hello")
    assert hash_file(a) == hash_file(b)


def test_one_char_changes_hash(tmp_path):
    f = tmp_path / "a.txt"
    f.write_text("hello")
    before = hash_file(f)
    f.write_text("hello!")
    assert hash_file(f) != before


def test_detects_added_modified_deleted(tmp_path):
    (tmp_path / "keep.txt").write_text("same")
    (tmp_path / "edit.txt").write_text("v1")
    (tmp_path / "remove.txt").write_text("bye")
    baseline = build_snapshot(tmp_path)

    (tmp_path / "edit.txt").write_text("v2")
    (tmp_path / "remove.txt").unlink()
    (tmp_path / "new.exe").write_text("payload")
    changes = {c["path"]: c for c in compare(baseline, build_snapshot(tmp_path))}

    assert changes["edit.txt"]["change"] == "MODIFIED"
    assert changes["remove.txt"]["change"] == "DELETED"
    assert changes["new.exe"]["change"] == "ADDED"
    assert changes["new.exe"]["severity"] == "High"
    assert "keep.txt" not in changes


def test_severity_rules():
    assert severity_for("payload.dll", "ADDED") == "High"
    assert severity_for("notes.txt", "MODIFIED") == "Medium"
    assert severity_for("notes.txt", "ADDED") == "Low"
