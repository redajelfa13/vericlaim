"""Publish the static site to the `gh-pages` branch of the `team` remote (D59). Only that branch is written.

Builds `build/pages/` (see `build_pages.py`), puts it in a fresh one-commit repository and force-pushes it to
`gh-pages`; your working branch and `main` are never touched. Needs push rights on the remote (the same login as for
`git push`). Then, once, in the GitHub repository: Settings > Pages > Deploy from a branch > `gh-pages` / `(root)` > Save
(see docs/GITHUB_PAGES.md).

    python scripts/publish_pages.py            # build, commit, push to the "team" remote
    python scripts/publish_pages.py --remote X # another remote (its PUSH url is checked first)
    python scripts/publish_pages.py --dry-run  # build and commit in a temporary folder, push nothing
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
BRANCH = "gh-pages"
DEFAULT_REMOTE = "team"
# The AXA submission fork is frozen: never push there. Checked on the remote's PUSH url.
FORBIDDEN = ("HANINIMarwa/HackShield-Graduate-Hackathon-2026", "NO_PUSH_TO_AXA_FORK")


def check_push_url(remote: str, url: str) -> str:
    """Return `url`, or exit with an error if it points at the frozen AXA fork (or its lock placeholder)."""
    if any(bad.lower() in url.lower() for bad in FORBIDDEN):
        raise SystemExit(
            f"REFUSED: the push url of remote '{remote}' is '{url}', the frozen AXA submission fork. "
            f"Publishing there is forbidden; use the '{DEFAULT_REMOTE}' remote."
        )
    return url


def git(*args: str, cwd: Path) -> str:
    """Run git, return its output, raise with git's message on failure."""
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if done.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def identity() -> list[str]:
    """Return the `-c` options that author the gh-pages commit with your git identity, or exit if none is set."""
    options = []
    for key in ("user.name", "user.email"):
        try:
            value = git("config", key, cwd=ROOT)
        except SystemExit:
            value = ""
        if not value:
            raise SystemExit(f'No git identity: {key} is not set. Run: git config {key} "..." and publish again.')
        options += ["-c", f"{key}={value}"]
    return options


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dry-run", action="store_true", help="commit in a temporary folder and push nothing")
    parser.add_argument("--remote", default=DEFAULT_REMOTE, help=f"remote to publish to (default: {DEFAULT_REMOTE})")
    args = parser.parse_args(argv)
    author = identity()
    from build_pages import build

    site = build()
    # --push: the push url, not the fetch url (the AXA fork's fetch url is real, its push url is the lock).
    remote = check_push_url(args.remote, git("remote", "get-url", "--push", args.remote, cwd=ROOT))
    head = git("rev-parse", "--short", "HEAD", cwd=ROOT)
    with tempfile.TemporaryDirectory(prefix="vericlaim-pages-") as tmp:
        work = Path(tmp) / "site"
        shutil.copytree(site, work)
        git("init", "-q", "-b", BRANCH, cwd=work)
        git("add", "-A", cwd=work)
        git(*author, "commit", "-q", "-m", f"Static site built from {head}", cwd=work)
        if args.dry_run:
            print(f"dry run: {git('rev-list', '--count', 'HEAD', cwd=work)} commit, {len(git('ls-files', cwd=work).splitlines())} files, nothing pushed")
            return 0
        git("push", "--force", remote, f"HEAD:{BRANCH}", cwd=work)
    print(f"pushed {BRANCH} to {remote}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
