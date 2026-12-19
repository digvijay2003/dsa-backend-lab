# DSA & Scalable Backend Lab

Daily engineering log of Data Structures & Algorithms, scalable backend micro-problems, and system design deep dives.

**Live Dashboard:** [https://digvijay2003.github.io/dsa-backend-lab/](https://digvijay2003.github.io/dsa-backend-lab/)

---

## Repository Structure

~~~text
dsa-backend-lab/
├── dsa/                    # Algorithm solutions (any language)
├── backend/                # Scalable backend problems & benchmarks (any language)
├── system-design/          # Architecture write-ups (.md) & prototypes
├── scripts/
│   └── track.py            # Scans files -> generates site/data.json -> commits & pushes
├── site/
│   ├── index.html          # Filterable static dashboard (reads data.json)
│   └── data.json           # Auto-generated catalog of all solved files
└── .github/workflows/
    └── deploy.yml          # CI/CD: rebuilds data.json and deploys ./site to GitHub Pages
~~~

---

## Adding a Solved Problem

Create a single file directly inside `dsa/`, `backend/`, or `system-design/` in **any language** (`.py`, `.cpp`, `.go`, `.ts`, `.rs`, `.sql`, `.sh`, `.md`, etc.). Compiled binaries and build artifacts are skipped automatically.

Add optional metadata tags within the first 25 lines using your language's comment syntax (`#`, `//`, `--`, `/* */`, or plain text in `.md`):

~~~python
# Title: Subarray Sum Equals K
# Topic: Arrays & Hashing
# Difficulty: Moderate
# Date: 2026-12-20
# URL: [https://leetcode.com/problems/subarray-sum-equals-k/](https://leetcode.com/problems/subarray-sum-equals-k/)
~~~

~~~cpp
// Title: Lock-Free Ring Buffer
// Topic: Concurrency
// Difficulty: Hard
// Date: 2026-12-20
~~~

* **Allowed difficulties:** `easy`, `moderate` (or `medium`), `hard`, `extreme`
* **Fallbacks:** If any tag is omitted, `track.py` derives the title from the filename, defaults topic to `general`, difficulty to `moderate`, and date to the file's last modified date.

---

## Daily Commands

### 1. Rebuild the Index Only
Scans `dsa/`, `backend/`, and `system-design/` and regenerates `site/data.json`:

~~~bash
python3 scripts/track.py build
~~~

### 2. Preview the Dashboard Locally
Do not open `site/index.html` directly via `file://` (browsers block `fetch("./data.json")`). Serve it over localhost instead:

~~~bash
python3 scripts/track.py build && python3 -m http.server 8000 --directory site
~~~

Open **http://localhost:8000** in your browser. Press `Ctrl + C` to stop.

### 3. Push Updates (Centralized Across All Folders)
Rebuilds `site/data.json`, stages all changes across the repo, commits, and pushes to `main`:

~~~bash
./scripts/track.py push -m "day 1: subarray sum + keyset pagination"
~~~

Or omit `-m` for an automatic dated commit (`log: YYYY-MM-DD`):

~~~bash
./scripts/track.py push
~~~

Standard Git also works from any folder inside the repo (GitHub Actions rebuilds `data.json` automatically):

~~~bash
git add -A && git commit -m "solve: problem name" && git push
~~~

---

## Optional WSL Shortcuts (`~/.bashrc`)

Add these functions once to `~/.bashrc` and run `source ~/.bashrc` to run build, preview, and push from any directory:

~~~bash
labpush() {
  if [ -n "$1" ]; then
    python3 ~/dsa-backend-lab/scripts/track.py push -m "$*"
  else
    python3 ~/dsa-backend-lab/scripts/track.py push
  fi
}

labview() {
  python3 ~/dsa-backend-lab/scripts/track.py build && \
  python3 -m http.server 8000 --directory ~/dsa-backend-lab/site
}
~~~

Usage from anywhere in WSL:
* `labview` — rebuilds `data.json` and starts `http://localhost:8000`
* `labpush` — rebuilds, commits, and pushes all changes with today's date
* `labpush day 1 solutions` — rebuilds, commits, and pushes with a custom message

---

## How CI/CD Works

Every push to `main` triggers `.github/workflows/deploy.yml`:
1. Checks out the repository and sets up Python 3.12.
2. Runs `python3 scripts/track.py build` to regenerate `site/data.json`.
3. Uploads only the `./site` directory as a GitHub Pages artifact.
4. Deploys to `[https://digvijay2003.github.io/dsa-backend-lab/](https://digvijay2003.github.io/dsa-backend-lab/)` (usually live within ~45 seconds).
