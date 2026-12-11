import os
from datetime import datetime

from config import CRITICAL_EXTENSIONS
from fim.baseline import build_snapshot, load_baseline


def severity_for(path, change):
    """Rate a change: High for critical file types, Medium for edits/deletes, Low otherwise."""
    if os.path.splitext(path)[1].lower() in CRITICAL_EXTENSIONS:
        return "High"
    if change in ("MODIFIED", "DELETED"):
        return "Medium"
    return "Low"


def compare(baseline_files, current_files):
    """Return a list of changes between two snapshots."""
    changes = []
    for path, info in current_files.items():
        old = baseline_files.get(path)
        if old is None:
            changes.append({"path": path, "change": "ADDED",
                            "old_hash": None, "new_hash": info["hash"]})
        elif old["hash"] != info["hash"]:
            changes.append({"path": path, "change": "MODIFIED",
                            "old_hash": old["hash"], "new_hash": info["hash"]})
    for path, info in baseline_files.items():
        if path not in current_files:
            changes.append({"path": path, "change": "DELETED",
                            "old_hash": info["hash"], "new_hash": None})
    for c in changes:
        c["severity"] = severity_for(c["path"], c["change"])
    order = {"High": 0, "Medium": 1, "Low": 2}
    return sorted(changes, key=lambda c: (order[c["severity"]], c["path"]))


def run_scan():
    baseline = load_baseline()
    if baseline is None:
        raise FileNotFoundError("No baseline found. Create a baseline first.")
    current = build_snapshot(baseline["root"])
    return {
        "root": baseline["root"],
        "scanned_at": datetime.now().isoformat(timespec="seconds"),
        "baseline_files": len(baseline["files"]),
        "total_files": len(current),
        "changes": compare(baseline["files"], current),
    }
