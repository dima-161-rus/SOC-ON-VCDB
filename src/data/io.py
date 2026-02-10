import os
import time
import urllib.request
import zipfile
from typing import Optional


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def download_file(url: str, dest: str, retries: int = 2, backoff: float = 1.5) -> str:
    ensure_dir(os.path.dirname(dest))
    attempt = 0
    while True:
        try:
            with urllib.request.urlopen(url) as resp:
                data = resp.read()
            with open(dest, "wb") as f:
                f.write(data)
            return dest
        except Exception:
            if attempt >= retries:
                raise
            time.sleep(backoff ** attempt)
            attempt += 1


def extract_zip(zip_path: str, out_dir: str, member: Optional[str] = None) -> str:
    ensure_dir(out_dir)
    with zipfile.ZipFile(zip_path, "r") as zf:
        if member:
            zf.extract(member, out_dir)
            return os.path.join(out_dir, member)
        zf.extractall(out_dir)
    return out_dir
