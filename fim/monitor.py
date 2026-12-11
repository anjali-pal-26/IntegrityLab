import os
import time
from datetime import datetime

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from config import EXCLUDE_DIRS
from fim.baseline import is_excluded, load_baseline
from fim.database import save_alert
from fim.hasher import hash_file
from fim.scanner import severity_for


class IntegrityHandler(FileSystemEventHandler):
    """Reacts to file events and compares each file against its last known hash."""

    def __init__(self, baseline):
        self.root = baseline["root"]
        # copy of the baseline that we update as changes are reported,
        # so one edit does not raise the same alert again and again
        self.known = {p: i["hash"] for p, i in baseline["files"].items()}

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace("\\", "/")

    def _ignored(self, path):
        parts = set(self._rel(path).split("/"))
        return is_excluded(path) or bool(parts & EXCLUDE_DIRS)

    def _alert(self, rel, change, old_hash, new_hash):
        sev = severity_for(rel, change)
        save_alert(rel, change, sev, old_hash, new_hash)
        stamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{stamp}] [{sev:<6}] {change:<8} {rel}")

    def _check(self, path):
        if self._ignored(path) or not os.path.isfile(path):
            return
        rel = self._rel(path)
        new_hash = hash_file(path)
        if new_hash is None:
            return
        old_hash = self.known.get(rel)
        if old_hash is None:
            self._alert(rel, "ADDED", None, new_hash)
        elif old_hash != new_hash:
            self._alert(rel, "MODIFIED", old_hash, new_hash)
        self.known[rel] = new_hash

    def _gone(self, path):
        if self._ignored(path):
            return
        rel = self._rel(path)
        if rel in self.known:
            self._alert(rel, "DELETED", self.known.pop(rel), None)

    def on_created(self, event):
        if not event.is_directory:
            self._check(event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self._check(event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self._gone(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self._gone(event.src_path)
            self._check(event.dest_path)


def run_monitor():
    baseline = load_baseline()
    if baseline is None:
        raise FileNotFoundError("No baseline found. Create a baseline first.")
    handler = IntegrityHandler(baseline)
    observer = Observer()
    observer.schedule(handler, baseline["root"], recursive=True)
    observer.start()
    print(f"Monitoring {baseline['root']} in real time. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
