#!/usr/bin/env python3
"""Copy theme.css from OverKill Hill, where it is edited, into this site.

The file is the same on overkillhill.com, glee-fully.tools and askjamie.bot.
A site with an assets/fonts/ folder also gets the font files that the stylesheet
names. The exact source commit is written to scripts/theme-css-source.json.

Usage:
    python3 scripts/sync-theme-css.py                    # latest OverKill Hill main
    python3 scripts/sync-theme-css.py --revision <sha>   # one exact commit
    python3 scripts/sync-theme-css.py --check            # is the local copy untouched?

Nothing is written when a check fails. When a follow-up step fails, the files are
new but the record is gone, so the next run repeats the steps. Exit codes: 0 done or
already current, 1 when a check or a step failed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://github.com/OKHP3/OverKill-Hill.git"
THEME = "assets/css/theme.css"
FONT_LOADER = "assets/js/brandguard-fonts.js"
RECORD = "scripts/theme-css-source.json"
FONT_RE = re.compile(r"/(assets/fonts/([a-z0-9-]+)\.woff2)")
# The last line of the file. Without it, the source was cut short.
END = "/* @shared-theme:end */"
# Text that a complete shared stylesheet always holds.
REQUIRED = (
    "@forge-tokens:start",
    "@forge-tokens:end",
    ".glee-main .site-header",
    ".askjamie-main .site-header",
    ":where(.glee-main *, .askjamie-main *)",
)
# Follow-up steps that a site may have. Missing scripts are skipped. Fingerprints come last.
HOOKS = (
    "scripts/sync-portfolio-stats.py",
    "scripts/build-search-index.py",
    "scripts/sync-universe-map.py",
    "scripts/sync-css-version.py",
    "scripts/cache-bust.py",
)


class SyncError(Exception):
    """A check failed, so nothing may be written."""


def digest(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def git(repo: Path, *args: str) -> bytes:
    result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if result.returncode:
        raise SyncError(f"git {args[0]} failed: {result.stderr.decode(errors='replace').strip()}")
    return result.stdout


def fetch(source: str, revision: str | None, into: Path) -> str:
    """Download one commit and return its full SHA."""
    if revision and not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise SyncError("--revision needs a full 40-character commit SHA")
    git(into, "init", "--quiet")
    git(into, "fetch", "--quiet", "--depth=1", source, revision or "main")
    return git(into, "rev-parse", "FETCH_HEAD").decode().strip()


def check_theme(css: str) -> None:
    missing = [text for text in REQUIRED if text not in css]
    if missing:
        raise SyncError("the source theme.css is not the complete shared stylesheet. Missing: " + ", ".join(missing))
    if not css.rstrip().endswith(END):
        raise SyncError(f"the source theme.css was cut short. Its last line must be {END}")
    bare = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if bare.count("{") != bare.count("}"):
        raise SyncError("the source theme.css has unbalanced braces")


def check_local(root: Path) -> None:
    """Refuse to overwrite an edit that was made here instead of at the source."""
    sha256 = recorded(root)
    if sha256 is None:
        raise SyncError(f"{RECORD} is missing or damaged, so local edits cannot be ruled out")
    if sha256 != digest((root / THEME).read_bytes()):
        raise SyncError(f"{THEME} was edited in this repository. Move the edit to OverKill Hill's {THEME} first")


def collect(repo: Path, sha: str, root: Path) -> dict[str, bytes]:
    """Read the stylesheet and everything it needs from the source commit."""
    def read(path: str) -> bytes:
        return git(repo, "show", f"{sha}:{path}")

    files = {THEME: read(THEME)}
    check_theme(files[THEME].decode("utf-8"))
    if (root / FONT_LOADER).exists():
        files[FONT_LOADER] = read(FONT_LOADER)
    if not (root / "assets/fonts").is_dir():
        return files  # this site loads its fonts from a font service
    text = "\n".join(data.decode("utf-8") for data in files.values())
    fonts = dict(FONT_RE.findall(text))
    for path in fonts:
        files[path] = read(path)
    for path in git(repo, "ls-tree", "--name-only", sha, "assets/fonts/").decode().split():
        family = Path(path).name.removesuffix("-license.txt")
        if path.endswith("-license.txt") and any(name.startswith(family) for name in fonts.values()):
            files[path] = read(path)
    return files


def recorded(root: Path) -> str | None:
    try:
        return json.loads((root / RECORD).read_text(encoding="utf-8"))["sha256"]
    except (OSError, ValueError, KeyError, TypeError):
        return None


def sync(root: Path, source: str, revision: str | None, force: bool = False) -> list[str]:
    """Return the paths that were written. The record comes last, when everything else is done."""
    with tempfile.TemporaryDirectory() as folder:
        repo = Path(folder)
        sha = fetch(source, revision, repo)
        files = collect(repo, sha, root)
    theme = digest(files[THEME])
    if not force and digest((root / THEME).read_bytes()) != theme:
        check_local(root)
    changed = [path for path, data in files.items()
               if not (root / path).exists() or digest((root / path).read_bytes()) != digest(data)]
    if not changed and recorded(root) == theme:
        return []
    (root / RECORD).unlink(missing_ok=True)  # a run that stops halfway leaves no record
    for path in changed:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(files[path])
    for hook in HOOKS:
        if (root / hook).exists():
            subprocess.run([sys.executable, hook], cwd=root, check=True, stdout=subprocess.DEVNULL)
    record = {"repository": "OKHP3/OverKill-Hill", "revision": sha, "sha256": theme}
    (root / RECORD).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return [*changed, RECORD]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--revision", help="full commit SHA in OverKill Hill (default: latest main)")
    parser.add_argument("--source", default=SOURCE, help=argparse.SUPPRESS)
    parser.add_argument("--check", action="store_true", help="only check that the local copy was not edited here")
    parser.add_argument("--force", action="store_true", help="overwrite the local copy even when it was edited here")
    args = parser.parse_args()
    try:
        if args.check:
            check_local(ROOT)
            print(f"{THEME} matches its recorded source.")
            return 0
        changed = sync(ROOT, args.source, args.revision, args.force)
    except (SyncError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("\n".join(["Updated:", *changed]) if changed else f"{THEME} is already current.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
