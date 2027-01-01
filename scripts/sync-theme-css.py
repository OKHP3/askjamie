#!/usr/bin/env python3
"""Copy the shared files from OverKill Hill, where they are edited, into this site.

theme.css, app.js and mermaid-init.js are the same on overkillhill.com, glee-fully.tools
and askjamie.bot. mermaid-init.js stays as it is while the two sites vendor different
Mermaid versions.
A site with an assets/fonts/ folder also gets the font files that the stylesheet
names. The exact source commit and file hashes are written to scripts/theme-css-source.json.

Usage:
    python3 scripts/sync-theme-css.py                    # latest OverKill Hill main
    python3 scripts/sync-theme-css.py --revision <sha>   # one exact commit
    python3 scripts/sync-theme-css.py --check            # are the local copies untouched?

Nothing is written when a check fails. When a follow-up step fails, the files are
new but the record is gone, so the next run repeats the steps. To undo such a run,
restore the files and the record with git. Exit codes: 0 done or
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
MERMAID = "assets/js/mermaid-init.js"
MERMAID_VERSION = "assets/vendor/mermaid/VERSION"
APP = "assets/js/app.js"
# The files that must never be edited here.
SHARED = (THEME, APP, MERMAID)
RECORD = "scripts/theme-css-source.json"
ASSET_RE = re.compile(r"/(assets/(?:css|js|vendor)/[\w./-]+\.(?:css|m?js))")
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
    "scripts/generate-csp.py",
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


def check_local(root: Path, paths: tuple[str, ...] = SHARED) -> None:
    """Refuse to overwrite an edit that was made here instead of at the source."""
    known = recorded(root)
    for path in paths:
        if path not in known:
            raise SyncError(f"{RECORD} is damaged or does not list {path}, so local edits cannot be ruled out. "
                            "Restore it with git, then run this again")
        if known[path] != local(root, path):
            raise SyncError(f"{path} was edited in this repository. Move the edit to OverKill Hill's {path} first")


def collect(repo: Path, sha: str, root: Path) -> dict[str, bytes]:
    """Read the shared files and the fonts they need from the source commit."""
    def read(path: str) -> bytes:
        return git(repo, "show", f"{sha}:{path}")

    files = {path: read(path) for path in SHARED}
    version = root / MERMAID_VERSION
    if not version.exists() or version.read_bytes().split() != read(MERMAID_VERSION).split():
        del files[MERMAID]  # it is written for one Mermaid version
        print(f"::warning::{MERMAID} was left as it is. Bring {MERMAID_VERSION} level with OverKill Hill first.")
    check_theme(files[THEME].decode("utf-8"))
    if (root / FONT_LOADER).exists():
        files[FONT_LOADER] = read(FONT_LOADER)
    if not (root / "assets/fonts").is_dir():
        return files  # this site loads its fonts from a font service
    text = "\n".join(files[path].decode("utf-8") for path in (THEME, FONT_LOADER) if path in files)
    fonts = dict(FONT_RE.findall(text))
    for path in fonts:
        files[path] = read(path)
    for path in git(repo, "ls-tree", "--name-only", sha, "assets/fonts/").decode().split():
        family = Path(path).name.removesuffix("-license.txt")
        if path.endswith("-license.txt") and any(name.startswith(family) for name in fonts.values()):
            files[path] = read(path)
    return files


def warn_about_new_files(files: dict[str, bytes], root: Path) -> None:
    """Name files that a script asks for since the last sync and that this site lacks."""
    for path in SHARED:
        if path not in files or not (root / path).exists():
            continue
        new, old = (set(ASSET_RE.findall(data.decode("utf-8"))) for data in (files[path], (root / path).read_bytes()))
        for asset in sorted(new - old - set(files)):
            if not (root / asset).exists():
                print(f"::warning::{path} now names {asset}, which this site does not have. Add it if this site uses it.")


def local(root: Path, path: str) -> str | None:
    return digest((root / path).read_bytes()) if (root / path).exists() else None


def recorded(root: Path) -> dict[str, str]:
    try:
        return dict(json.loads((root / RECORD).read_text(encoding="utf-8"))["files"])
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def sync(root: Path, source: str, revision: str | None, force: bool = False) -> list[str]:
    """Return the paths that were written. The record comes last, when everything else is done."""
    with tempfile.TemporaryDirectory() as folder:
        repo = Path(folder)
        sha = fetch(source, revision, repo)
        files = collect(repo, sha, root)
    wanted = {path: digest(files[path]) if path in files else local(root, path) for path in SHARED}
    changed = [path for path, data in files.items() if local(root, path) != digest(data)]
    # A file that is left as it is must be unedited even with force, or the edit would become the record.
    check_local(root, tuple(path for path in SHARED if path not in files or (path in changed and not force)))
    if not changed and recorded(root) == wanted:
        return []
    warn_about_new_files(files, root)
    (root / RECORD).unlink(missing_ok=True)  # a run that stops halfway leaves no record
    for path in changed:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_bytes(files[path])
    for hook in HOOKS:
        if (root / hook).exists():
            subprocess.run([sys.executable, hook], cwd=root, check=True, stdout=subprocess.DEVNULL)
    for path in SHARED:
        if local(root, path) != wanted[path]:
            raise SyncError(f"a follow-up step changed {path}, because it names a file that is not the same version "
                            f"here as in OverKill Hill. Bring that file level, restore {path} and {RECORD} with git and run this again")
    record = {"repository": "OKHP3/OverKill-Hill", "revision": sha, "files": wanted}
    (root / RECORD).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return [*changed, RECORD]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--revision", help="full commit SHA in OverKill Hill (default: latest main)")
    parser.add_argument("--source", default=SOURCE, help=argparse.SUPPRESS)
    parser.add_argument("--check", action="store_true", help="only check that the local copies were not edited here")
    parser.add_argument("--force", action="store_true", help="overwrite the local copies even when they were edited here")
    args = parser.parse_args()
    try:
        if args.check:
            check_local(ROOT)
            print("The shared files match their recorded source.")
            return 0
        changed = sync(ROOT, args.source, args.revision, args.force)
    except (SyncError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("\n".join(["Updated:", *changed]) if changed else "The shared files are already current.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
