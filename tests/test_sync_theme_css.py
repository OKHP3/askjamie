"""Checks for scripts/sync-theme-css.py, using a small local source repository."""
import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = next(parent / "scripts/sync-theme-css.py" for parent in Path(__file__).resolve().parents
              if (parent / "scripts/sync-theme-css.py").exists())
spec = importlib.util.spec_from_file_location("sync_theme_css", SCRIPT)
sync = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync)

GOOD = """/* @forge-tokens:start */ :root { --background: 1; } /* @forge-tokens:end */
@font-face { src: url("/assets/fonts/dm-sans-400-latin.woff2"); }
.glee-main .site-header { color: red; }
.askjamie-main .site-header { color: red; }
.primary-nav ul:where(.glee-main *, .askjamie-main *) { color: red; }
.last { color: red; }
/* @shared-theme:end */
"""


class SyncThemeCssTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source, self.site = Path(folder.name, "source"), Path(folder.name, "site")
        self.commit(GOOD)
        for name in ("assets/css", "assets/fonts", "assets/js", "assets/vendor/mermaid", "scripts"):
            (self.site / name).mkdir(parents=True)
        self.theme = self.site / sync.THEME
        for path in sync.SHARED:
            (self.site / path).write_text("old {}\n", encoding="utf-8")
        (self.site / sync.MERMAID_VERSION).write_text("13.0.0\n", encoding="utf-8")
        files = {path: sync.digest(b"old {}\n") for path in sync.SHARED}
        (self.site / sync.RECORD).write_text(json.dumps({"files": files}), encoding="utf-8")

    def read(self, path):
        return (self.site / path).read_text(encoding="utf-8")

    def commit(self, css, mermaid="13.0.0", app="app"):
        for path, text in ((sync.APP, app), (sync.MERMAID, "init"), (sync.MERMAID_VERSION, mermaid)):
            (self.source / path).parent.mkdir(parents=True, exist_ok=True)
            (self.source / path).write_text(text + "\n", encoding="utf-8")
        (self.source / "assets/css").mkdir(parents=True, exist_ok=True)
        (self.source / "assets/fonts").mkdir(parents=True, exist_ok=True)
        (self.source / sync.THEME).write_text(css, encoding="utf-8")
        for name in ("dm-sans-400-latin.woff2", "dm-sans-license.txt", "other-license.txt"):
            (self.source / "assets/fonts" / name).write_bytes(b"\x00" + name.encode())
        run = ["git", "-C", str(self.source), "-c", "user.name=t", "-c", "user.email=t@example.com",
               "-c", "commit.gpgsign=false"]
        subprocess.run([*run, "init", "--quiet", "--initial-branch=main"], check=True)
        subprocess.run([*run, "add", "-A"], check=True)
        subprocess.run([*run, "commit", "--quiet", "--allow-empty", "-m", "x"], check=True)

    def run_sync(self, **options):
        return sync.sync(self.site, str(self.source), options.pop("revision", None), **options)

    def test_copies_the_shared_files_the_fonts_and_their_license(self):
        self.assertEqual(sorted(self.run_sync()), ["assets/css/theme.css", "assets/fonts/dm-sans-400-latin.woff2",
                                                   "assets/fonts/dm-sans-license.txt", sync.APP, sync.MERMAID,
                                                   sync.RECORD])
        self.assertEqual((self.read(sync.APP), self.read(sync.MERMAID)), ("app\n", "init\n"))
        self.assertEqual(self.theme.read_text(encoding="utf-8"), GOOD)
        self.assertRegex(json.loads((self.site / sync.RECORD).read_text())["revision"], r"^[0-9a-f]{40}$")
        self.assertEqual(self.run_sync(), [], "a second run changes nothing")

    def test_a_site_without_a_fonts_folder_gets_no_fonts(self):
        (self.site / "assets/fonts").rmdir()
        self.assertEqual(self.run_sync(), [*sync.SHARED, sync.RECORD])
        self.assertFalse((self.site / "assets/fonts").exists())

    def test_a_local_edit_is_never_overwritten(self):
        for path in sync.SHARED:
            with self.subTest(path=path):
                (self.site / path).write_text("old {} /* edited here */\n", encoding="utf-8")
                with self.assertRaisesRegex(sync.SyncError, path + " was edited in this repository"):
                    self.run_sync()
                self.assertEqual(self.read(path), "old {} /* edited here */\n")
                (self.site / path).write_text("old {}\n", encoding="utf-8")

    def test_the_diagram_script_waits_for_the_same_mermaid_version(self):
        self.commit(GOOD, mermaid="14.0.0")
        self.assertNotIn(sync.MERMAID, self.run_sync())
        self.assertEqual((self.read(sync.APP), self.read(sync.MERMAID)), ("app\n", "old {}\n"))
        sync.check_local(self.site)
        self.assertEqual(self.run_sync(), [])
        (self.site / sync.MERMAID).write_text("edited {}\n", encoding="utf-8")
        with self.assertRaisesRegex(sync.SyncError, "edited in this repository"):
            self.run_sync()
        with self.assertRaisesRegex(sync.SyncError, "edited in this repository"):
            self.run_sync(force=True)
        record = self.read(sync.RECORD)
        (self.site / sync.RECORD).unlink()
        with self.assertRaisesRegex(sync.SyncError, "Restore it with git"):
            self.run_sync()
        (self.site / sync.RECORD).write_text(record, encoding="utf-8")
        (self.site / sync.MERMAID).write_text("old {}\n", encoding="utf-8")
        (self.site / sync.MERMAID_VERSION).write_text("14.0.0\n", encoding="utf-8")
        self.assertEqual(self.run_sync(), [sync.MERMAID, sync.RECORD])

    def test_a_site_without_mermaid_keeps_its_diagram_script(self):
        (self.site / sync.MERMAID_VERSION).unlink()
        self.assertNotIn(sync.MERMAID, self.run_sync())

    def test_a_script_that_names_a_missing_file_gets_a_warning(self):
        (self.site / "assets/js/here.js").write_text("", encoding="utf-8")
        self.commit(GOOD, app='import("/assets/js/new.js"); import("/assets/js/here.js")')
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.run_sync()
        self.assertIn("::warning::assets/js/app.js now names assets/js/new.js", output.getvalue())
        self.assertNotIn("here.js", output.getvalue())

    def test_a_step_that_changes_a_shared_file_is_refused(self):
        hook = self.site / sync.HOOKS[-1]
        hook.write_text(f"open({sync.APP!r}, 'a').write('local hash')\n", encoding="utf-8")
        with self.assertRaisesRegex(sync.SyncError, "follow-up step changed assets/js/app.js"):
            self.run_sync()
        self.assertFalse((self.site / sync.RECORD).exists())

    def test_a_record_from_the_stylesheet_only_version_is_renewed(self):
        self.run_sync()
        (self.site / sync.RECORD).write_text(json.dumps({"sha256": sync.digest(GOOD.encode())}), encoding="utf-8")
        self.assertEqual(self.run_sync(), [sync.RECORD])
        sync.check_local(self.site)

    def test_an_incomplete_source_is_refused(self):
        for broken in ("", GOOD.replace("@forge-tokens:end", ""), GOOD.replace(".askjamie-main .site-header", ".x"),
                       GOOD.replace(":where(.glee-main *, .askjamie-main *)", ""),
                       GOOD[:GOOD.index(".last")], GOOD.replace(".last {", ".last {{")):
            with self.subTest(broken=broken[-40:]):
                self.commit(broken)
                with self.assertRaises(sync.SyncError):
                    self.run_sync()
                self.assertEqual(self.theme.read_text(encoding="utf-8"), "old {}\n")

    def test_a_missing_font_file_is_refused(self):
        self.commit(GOOD + '@font-face { src: url("/assets/fonts/absent.woff2"); }\n')
        with self.assertRaises(sync.SyncError):
            self.run_sync()
        self.assertEqual(self.theme.read_text(encoding="utf-8"), "old {}\n")

    def test_a_failed_step_is_repeated_by_the_next_run(self):
        hook = self.site / sync.HOOKS[-1]
        hook.write_text("raise SystemExit(1)\n", encoding="utf-8")
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_sync()
        hook.write_text("open('step-ran', 'w').close()\n", encoding="utf-8")
        self.assertEqual(self.run_sync(), [sync.RECORD])
        self.assertTrue((self.site / "step-ran").exists())
        sync.check_local(self.site)
        self.assertEqual(self.run_sync(), [])

    def test_a_failed_forced_run_is_repeated_too(self):
        self.run_sync()
        hook = self.site / sync.HOOKS[-1]
        hook.write_text("raise SystemExit(1)\n", encoding="utf-8")
        self.theme.write_text("edited {}\n", encoding="utf-8")
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_sync(force=True)
        hook.write_text("", encoding="utf-8")
        self.assertEqual(self.run_sync(), [sync.RECORD])

    def test_a_damaged_record_is_refused_or_repaired(self):
        (self.site / sync.RECORD).write_text("<<<<<<< HEAD\n", encoding="utf-8")
        with self.assertRaisesRegex(sync.SyncError, "damaged"):
            self.run_sync()
        self.run_sync(force=True)
        sync.check_local(self.site)

    def test_a_copy_made_by_hand_gets_its_record(self):
        self.theme.write_text(GOOD, encoding="utf-8")
        self.assertIn(sync.RECORD, self.run_sync())
        sync.check_local(self.site)

    def test_a_short_revision_is_refused(self):
        with self.assertRaisesRegex(sync.SyncError, "40-character"):
            self.run_sync(revision="abc1234")

    def test_the_committed_copy_matches_its_record(self):
        sync.check_local(SCRIPT.parents[1])


if __name__ == "__main__":
    unittest.main()
