#!/usr/bin/env python3
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "digvijay2003/dsa-backend-lab"
TRACKS = ("dsa", "backend", "system-design")
DIFFICULTIES = ("easy", "moderate", "hard", "extreme")
LANG_EXT = {"py": "py", "go": "go", "cpp": "cpp", "ts": "ts", "js": "js"}


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def cmd_new(args: argparse.Namespace) -> None:
    date_str = args.date or dt.date.today().isoformat()
    slug = slugify(args.slug)
    topic = slugify(args.topic)
    folder = ROOT / args.track / topic / f"{date_str}-{slug}"

    if folder.exists():
        sys.exit(f"Already exists: {folder.relative_to(ROOT)}")

    folder.mkdir(parents=True, exist_ok=True)
    title = args.title or args.slug.replace("-", " ").title()
    ext = LANG_EXT[args.lang]

    # 1. Starter solution file
    sol_file = folder / f"solution.{ext}"
    if ext == "py":
        sol_file.write_text(f'"""{title} ({args.track.upper()} - {args.difficulty})"""\n\n\ndef solve():\n    pass\n\n\nif __name__ == "__main__":\n    solve()\n')
    else:
        sol_file.write_text(f"// {title} ({args.track.upper()} - {args.difficulty})\n")

    # 2. Notes template tailored to track
    if args.track == "dsa":
        notes = f"# {title}\n\n## Core Idea\n-\n\n## Complexity\n- Time: O()\n- Space: O()\n\n## Edge Cases\n-\n"
    else:
        notes = f"# {title}\n\n## Problem & Bottleneck\n-\n\n## Architecture / Solution\n-\n\n## Trade-offs & Failure Modes\n-\n"
    (folder / "notes.md").write_text(notes)

    # 3. Metadata read by the static site builder
    meta = {
        "title": title,
        "track": args.track,
        "topic": topic,
        "difficulty": args.difficulty,
        "date": date_str,
        "language": args.lang,
        "problem_url": args.url or "",
        "repo_path": folder.relative_to(ROOT).as_posix(),
    }
    (folder / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(f"Created: {folder.relative_to(ROOT)}")


def build_index() -> Path:
    items = []
    for track in TRACKS:
        track_dir = ROOT / track
        if not track_dir.exists():
            continue
        for meta_file in track_dir.rglob("meta.json"):
            data = json.loads(meta_file.read_text())
            data["repo_path"] = meta_file.parent.relative_to(ROOT).as_posix()
            items.append(data)

    items.sort(key=lambda x: (x.get("date", ""), x.get("title", "")), reverse=True)
    out = ROOT / "site" / "data.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "repo": REPO,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "count": len(items),
        "items": items,
    }
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(f"Indexed {len(items)} items -> {out.relative_to(ROOT)}")
    return out


def cmd_push(args: argparse.Namespace) -> None:
    build_index()
    status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, check=True)
    if not status.stdout.strip():
        print("Nothing to commit.")
        return

    msg = args.message or f"log: daily update ({dt.date.today().isoformat()})"
    subprocess.run(["git", "add", "."], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", msg], cwd=ROOT, check=True)
    subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Daily DSA & Backend tracker CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_new = sub.add_parser("new", help="Scaffold a new problem folder")
    p_new.add_argument("track", choices=TRACKS)
    p_new.add_argument("topic", help="e.g. arrays-hashing, caching, queues")
    p_new.add_argument("slug", help="e.g. lru-cache-stampede")
    p_new.add_argument("--title", help="Display title")
    p_new.add_argument("--difficulty", choices=DIFFICULTIES, default="easy")
    p_new.add_argument("--lang", choices=LANG_EXT.keys(), default="py")
    p_new.add_argument("--url", default="", help="Optional problem URL")
    p_new.add_argument("--date", help="Override YYYY-MM-DD")
    p_new.set_defaults(func=cmd_new)

    p_build = sub.add_parser("build", help="Rebuild site/data.json")
    p_build.set_defaults(func=lambda _: build_index())

    p_push = sub.add_parser("push", help="Rebuild index, commit, and push to GitHub")
    p_push.add_argument("-m", "--message", help="Custom commit message")
    p_push.set_defaults(func=cmd_push)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
