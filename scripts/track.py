#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "digvijay2003/dsa-backend-lab"
TRACKS = ("dsa", "backend", "system-design")

# Skip binaries, media, DBs, and build artifacts instead of restricting languages
IGNORE_DIRS = {"__pycache__", "node_modules", ".venv", "venv", "dist", "build", "target"}
IGNORE_EXTS = {
    ".pyc", ".pyo", ".o", ".obj", ".so", ".dll", ".dylib", ".exe", ".out", ".bin",
    ".class", ".jar", ".db", ".sqlite", ".sqlite3", ".lock",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".pdf", ".zip", ".tar", ".gz",
}

# Supports #, //, --, /*, *, ;, <!--, or plain Markdown headers
TAG_RE = re.compile(
    r"^\s*(?:#|//|--|/\*|\*|;|<!--)?\s*(title|topic|difficulty|date|url)\s*:\s*(.+?)\s*(?:\*/|-->)?\s*$",
    re.I,
)


def is_binary(path: Path) -> bool:
    try:
        return b"\x00" in path.read_bytes()[:1024]
    except OSError:
        return True


def should_skip(path: Path, track_dir: Path) -> bool:
    rel_parts = path.relative_to(track_dir).parts
    if any(p.startswith(".") or p in IGNORE_DIRS for p in rel_parts):
        return True
    if path.name.lower() == "readme.md":
        return True
    if path.suffix.lower() in IGNORE_EXTS:
        return True
    return is_binary(path)


def parse_file(path: Path, track: str) -> dict:
    meta = {}
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()[:25]
    for line in lines:
        m = TAG_RE.match(line)
        if m:
            meta[m.group(1).lower()] = m.group(2).strip()

    stem = re.sub(r"^\d{4}-\d{2}-\d{2}[-_]", "", path.stem)
    default_title = re.sub(r"[-_]+", " ", stem).title()
    diff = (meta.get("difficulty") or "moderate").lower()
    if diff == "medium":
        diff = "moderate"

    return {
        "title": meta.get("title") or default_title,
        "track": track,
        "topic": meta.get("topic") or "general",
        "difficulty": diff,
        "date": meta.get("date") or dt.date.fromtimestamp(path.stat().st_mtime).isoformat(),
        "language": path.suffix.lstrip(".").lower() or path.name.lower(),
        "problem_url": meta.get("url", ""),
        "repo_path": path.relative_to(ROOT).as_posix(),
    }


def build_index() -> None:
    items = []
    for track in TRACKS:
        track_dir = ROOT / track
        if not track_dir.exists():
            continue
        for path in track_dir.rglob("*"):
            if not path.is_file() or should_skip(path, track_dir):
                continue
            items.append(parse_file(path, track))

    items.sort(key=lambda x: (x["date"], x["title"]), reverse=True)
    out = ROOT / "site" / "data.json"
    out.write_text(json.dumps({
        "repo": REPO,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "count": len(items),
        "items": items,
    }, indent=2) + "\n")
    print(f"Indexed {len(items)} files -> site/data.json")


def push(message: str | None) -> None:
    build_index()
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
    if not status.stdout.strip():
        print("Nothing to commit.")
        return
    msg = message or f"log: {dt.date.today().isoformat()}"
    subprocess.run(["git", "add", "."], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", msg], cwd=ROOT, check=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["build", "push"])
    p.add_argument("-m", "--message")
    args = p.parse_args()
    build_index() if args.cmd == "build" else push(args.message)
