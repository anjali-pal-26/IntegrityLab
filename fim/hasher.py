import hashlib
import os

from config import CHUNK_SIZE, HASH_ALGORITHM


def hash_file(path, algorithm=HASH_ALGORITHM):
    """Return the hex hash of a file, or None if it cannot be read."""
    h = hashlib.new(algorithm)
    try:
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, FileNotFoundError, IsADirectoryError, OSError):
        return None


def file_metadata(path):
    """Size in bytes and last-modified time of a file."""
    st = os.stat(path)
    return {"size": st.st_size, "modified": round(st.st_mtime, 2)}
