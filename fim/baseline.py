import json
import os
from datetime import datetime

from config import BASELINE_FILE, EXCLUDE_DIRS, EXCLUDE_EXTENSIONS, HASH_ALGORITHM
from fim.hasher import file_metadata, hash_file


def is_excluded(path):
    return os.path.splitext(path)[1].lower() in EXCLUDE_EXTENSIONS


def walk_files(root):
    """Yield every file path under root, skipping excluded folders and types."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for name in filenames:
            path = os.path.join(dirpath, name)
            if not is_excluded(path):
                yield path


def build_snapshot(root):
    """Hash every file under root -> {relative_path: {hash, size, modified}}."""
    files = {}
    for path in walk_files(root):
        digest = hash_file(path)
        if digest is None:          # locked or unreadable file
            continue
        try:
            meta = file_metadata(path)
        except OSError:
            continue
        rel = os.path.relpath(path, root).replace("\\", "/")
        files[rel] = {"hash": digest, **meta}
    return files


def create_baseline(root):
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise NotADirectoryError(f"Folder not found: {root}")
    baseline = {
        "root": root,
        "algorithm": HASH_ALGORITHM,
        "created": datetime.now().isoformat(timespec="seconds"),
        "files": build_snapshot(root),
    }
    with open(BASELINE_FILE, "w", encoding="utf-8") as f:
        json.dump(baseline, f, indent=2)
    return baseline


def load_baseline():
    if not os.path.exists(BASELINE_FILE):
        return None
    with open(BASELINE_FILE, encoding="utf-8") as f:
        return json.load(f)
