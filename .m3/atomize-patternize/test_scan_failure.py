#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Exercise the actual shell entry points with temporary isolated repositories."""
import os
import hashlib
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

BASE = Path(__file__).resolve().parent

class ScanFailure(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "repo"
        self.scripts = self.root / ".m3/atomize-patternize"
        self.scripts.mkdir(parents=True)
        for name in ("run.sh", "bootstrap.sh"):
            shutil.copyfile(BASE / name, self.scripts / name)
        self.target = self.root / ".m3/target/atomize-patternize"
        self.bin = Path(self.temp.name) / "bin"
        self.bin.mkdir()
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"])
        self.inventory = self.scripts / "inventory.tsv"
        self.receipt = self.target / "execution-receipt.tsv"

    def tearDown(self):
        self.temp.cleanup()

    def invoke(self, name):
        completed = subprocess.run(["bash", str(self.scripts / name)], env=self.env,
                                   capture_output=True, text=True, check=False)
        print(f"boundary={name} status={completed.returncode} stdout={completed.stdout.strip()!r} stderr={completed.stderr.strip()!r}")
        return completed

    def fail_find(self, partial=False):
        # The exact search returns a possible prefix and then an I/O failure.
        find = self.bin / "find"
        payload = 'printf "%s\\0" "$1/pom.xml"\n' if partial else ""
        find.write_text("#!/bin/sh\n" + payload + "echo simulated-traversal-failure >&2\nexit 1\n")
        find.chmod(0o755)

    def assert_refusal(self, result):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("M3_SOURCE_SCAN_FAILED", result.stderr)

    def test_bootstrap_refuses_empty_failed_traversal(self):
        self.fail_find()
        self.assert_refusal(self.invoke("bootstrap.sh"))
        self.assertFalse(self.inventory.exists())

    def test_bootstrap_refuses_partial_failed_traversal(self):
        (self.root / "pom.xml").write_text("<project/>")
        self.fail_find(partial=True)
        self.assert_refusal(self.invoke("bootstrap.sh"))
        self.assertFalse(self.inventory.exists())

    def test_run_refuses_failed_scan_matching_empty_manifest(self):
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.fail_find()
        self.assert_refusal(self.invoke("run.sh"))
        self.assertIn("analysisStatus\tNOT_RUN", self.receipt.read_text())
        self.assertNotIn("analysisStatus\tNO_JAVA_SOURCE_ROOTS", self.receipt.read_text())

    def test_run_refuses_failed_scan_matching_partial_manifest(self):
        (self.root / "pom.xml").write_text("<project/>")
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.fail_find(partial=True)
        self.assert_refusal(self.invoke("run.sh"))

    def test_failed_rebind_preserves_previous_inventory(self):
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        initial = self.inventory.read_bytes()
        self.env["SYNEXIA_REBIND_INVENTORY"] = "1"
        self.fail_find()
        self.assert_refusal(self.invoke("bootstrap.sh"))
        self.assertEqual(self.inventory.read_bytes(), initial)

    def test_missing_inventory_invalidates_current_receipt(self):
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.inventory.unlink()
        result = self.invoke("run.sh")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("M3_PLAN_INVENTORY_REQUIRED", result.stderr)
        self.assertIn("analysisStatus\tNOT_RUN", self.receipt.read_text())

    def test_stale_success_not_current_after_drift(self):
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.assertIn("analysisStatus\tNO_JAVA_SOURCE_ROOTS", self.receipt.read_text())
        (self.root / "Changed.java").write_text("class Changed {}")
        result = self.invoke("run.sh")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("M3_SOURCE_CONTENT_DRIFT", result.stderr)
        self.assertIn("analysisStatus\tNOT_RUN", self.receipt.read_text())
        self.assertNotIn("analysisStatus\tNO_JAVA_SOURCE_ROOTS", self.receipt.read_text())

    def test_java_recipe_entrypoint_pass_and_preflight_refusal(self):
        (self.root / "Main.java").write_text("class Main {}")
        (self.root / "pom.xml").write_text("<project/>")
        wrapper = self.root / "mvnw"
        attempts = Path(self.temp.name) / "maven-calls"
        wrapper.write_text("#!/bin/sh\nprintf '%s\\n' invoked >> \"$M3_TEST_CALLS\"\n")
        wrapper.chmod(0o755)
        self.env["M3_TEST_CALLS"] = str(attempts)
        self.env["SYNEXIA_RECIPE_VERSION"] = "fixture"
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.assertIn("analysisStatus\tPASS", self.receipt.read_text())
        self.assertEqual(attempts.read_text(), "invoked\n")
        self.fail_find()
        self.assert_refusal(self.invoke("run.sh"))
        self.assertIn("analysisStatus\tNOT_RUN", self.receipt.read_text())
        self.assertEqual(attempts.read_text(), "invoked\n")

    def test_healthy_inventory_and_receipt_replay_identical(self):
        (self.root / "pom.xml").write_text("<project/>")
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        initial = self.inventory.read_bytes()
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        first = self.receipt.read_bytes()
        self.assertEqual(self.invoke("run.sh").returncode, 0)
        self.assertEqual(self.inventory.read_bytes(), initial)
        self.assertEqual(self.receipt.read_bytes(), first)

    def java_setup(self, reactor=True, exit_code=0):
        (self.root / "Main.java").write_text("class Main {}")
        if reactor:
            (self.root / "pom.xml").write_text("<project/>")
        wrapper = self.root / "mvnw"
        wrapper.write_text(f"#!/bin/sh\nprintf '%s\\n' invoked >> \"$M3_TEST_CALLS\"\nexit {exit_code}\n")
        wrapper.chmod(0o755)
        calls = Path(self.temp.name) / "maven-calls"
        self.env["M3_TEST_CALLS"] = str(calls)
        self.env["SYNEXIA_RECIPE_VERSION"] = "fixture"
        self.assertEqual(self.invoke("bootstrap.sh").returncode, 0)
        return calls

    def assert_status(self, value):
        rows = [line.split("\t", 1)[1] for line in self.receipt.read_text().splitlines()
                if line.startswith("analysisStatus\t")]
        self.assertEqual([value], rows)

    def test_missing_recipe_version_has_explicit_not_run(self):
        calls = self.java_setup()
        self.env.pop("SYNEXIA_RECIPE_VERSION")
        result = self.invoke("run.sh")
        self.assertNotEqual(0, result.returncode)
        self.assert_status("NOT_RUN")
        self.assertFalse(calls.exists())

    def test_failed_maven_reactor_has_explicit_fail(self):
        calls = self.java_setup(exit_code=17)
        result = self.invoke("run.sh")
        self.assertEqual(17, result.returncode)
        self.assert_status("FAIL")
        self.assertEqual("invoked\n", calls.read_text())

    def test_failed_external_envelope_has_explicit_fail(self):
        calls = self.java_setup(reactor=False, exit_code=19)
        result = self.invoke("run.sh")
        self.assertEqual(19, result.returncode)
        self.assert_status("FAIL")
        self.assertEqual("invoked\n", calls.read_text())

    def test_success_then_failed_maven_has_one_current_status(self):
        self.java_setup()
        self.assertEqual(0, self.invoke("run.sh").returncode)
        self.assert_status("PASS")
        first = self.receipt.read_bytes()
        self.receipt.chmod(0o640)
        self.assertEqual(0, self.invoke("run.sh").returncode)
        self.assertEqual(first, self.receipt.read_bytes())
        self.assertEqual(0o640, self.receipt.stat().st_mode & 0o777)
        # Wrapper is outside the Java/POM content manifest.
        wrapper = self.root / "mvnw"
        wrapper.write_text("#!/bin/sh\nexit 23\n")
        self.assertEqual(23, self.invoke("run.sh").returncode)
        self.assert_status("FAIL")


    def alter_inventory(self, field, value, *, rehash=False, duplicate=False):
        rows = [line.split("\t", 1) for line in self.inventory.read_text().splitlines()]
        if duplicate:
            rows.append([field, value])
        else:
            for row in rows:
                if row[0] == field:
                    row[1] = value
        if rehash:
            single = dict(rows)
            plan = "\n".join(["M3-REPOSITORY-ATOM-PATTERN-BOOTSTRAP/1", single["mode"],
                              "\x1f".join(v for k, v in rows if k == "pom"),
                              "\x1f".join(v for k, v in rows if k == "javaRoot"),
                              single["inspectedFiles"]])
            root = hashlib.sha256(plan.encode()).hexdigest()
            if field == "root":
                root = value
            for row in rows:
                if row[0] == "root":
                    row[1] = root
                elif row[0] == "boundRoot":
                    row[1] = hashlib.sha256("\n".join([
                        "M3-REPOSITORY-ATOM-PATTERN-BOOTSTRAP-BOUND/1",
                        root, single["contentRoot"]]).encode()).hexdigest()
        self.inventory.write_text("".join("\t".join(row) + "\n" for row in rows))

    def assert_inventory_refused(self, result, calls):
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_", result.stderr)
        self.assert_status("NOT_RUN")
        self.assertFalse(calls.exists())

    def test_forged_bound_root_is_refused_before_recipe(self):
        calls = self.java_setup()
        self.alter_inventory("boundRoot", "0" * 64)
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_forged_plan_root_with_consistent_bound_is_refused(self):
        calls = self.java_setup()
        self.alter_inventory("root", "0" * 64, rehash=True)
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_resealed_wrong_pom_roster_is_refused(self):
        calls = self.java_setup()
        self.alter_inventory("pom", "unrelated/pom.xml", rehash=True)
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_resealed_wrong_java_root_roster_is_refused(self):
        calls = self.java_setup()
        self.alter_inventory("javaRoot", "unrelated", rehash=True)
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_wrong_java_count_is_refused(self):
        calls = self.java_setup()
        self.alter_inventory("javaFiles", "7")
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_duplicate_schema_is_refused(self):
        calls = self.java_setup()
        self.alter_inventory("schema", "BOOTSTRAP_V1", duplicate=True)
        self.assert_inventory_refused(self.invoke("run.sh"), calls)

    def test_non_java_changes_still_preserve_content_bound_contract(self):
        self.java_setup()
        self.assertEqual(0, self.invoke("run.sh").returncode)
        first = self.receipt.read_bytes()
        (self.root / "docs.txt").write_text("out of scope")
        self.assertEqual(0, self.invoke("run.sh").returncode)
        self.assertEqual(first, self.receipt.read_bytes())

    def during_analysis(self, action, *, reactor=True):
        """WHAT: Observe the last selected snapshot when a wrapper acts.
        HOW: Run a fixed fixture action after preflight, then check custody.
        WHY: The published receipt must describe the original manifest.
        """
        calls = self.java_setup(reactor=reactor)
        expected = (self.target / "source-files.tsv").read_bytes()
        (self.root / "mvnw").write_text(
            '#!/bin/sh\nset -eu\ncd "$(dirname "$0")"\n'
            'echo invoked >> "$M3_TEST_CALLS"\n' + action + '\n')
        result = self.invoke("run.sh")
        self.assertEqual("invoked\n", calls.read_text())
        self.assertEqual(expected, (self.target / "source-files.tsv").read_bytes())
        self.assertFalse(list(self.target.glob("postflight.*")))
        return result

    def test_reactor_rejects_same_size_source_edit(self):
        result = self.during_analysis("printf 'class Next {}' > Main.java")
        self.assertEqual(4, result.returncode)
        self.assertIn("M3_SOURCE_CHANGED_DURING_ANALYSIS", result.stderr)
        self.assert_status("FAIL")

    def test_external_envelope_rejects_new_source(self):
        result = self.during_analysis("printf 'class New {}' > New.java", reactor=False)
        self.assertEqual(4, result.returncode)
        self.assertIn("M3_SOURCE_CHANGED_DURING_ANALYSIS", result.stderr)
        self.assert_status("FAIL")

    def test_reactor_rejects_removed_pom(self):
        result = self.during_analysis("rm pom.xml")
        self.assertEqual(4, result.returncode)
        self.assertIn("M3_SOURCE_CHANGED_DURING_ANALYSIS", result.stderr)
        self.assert_status("FAIL")

    def test_failed_final_scan_never_publishes_pass(self):
        self.env["M3_TEST_FIND"] = shutil.which("find")
        finder = self.bin / "find"
        finder.write_text('#!/bin/sh\n[ ! -e "$1/after-analysis" ] || exit 1\n'
                          'exec "$M3_TEST_FIND" "$@"\n')
        finder.chmod(0o755)
        result = self.during_analysis("touch after-analysis")
        self.assertEqual(4, result.returncode)
        self.assertIn("M3_SOURCE_SCAN_FAILED", result.stderr)
        self.assert_status("FAIL")

    def test_maven_failure_precedes_recheck(self):
        result = self.during_analysis("rm Main.java\nexit 25")
        self.assertEqual(25, result.returncode)
        self.assert_status("FAIL")

    def test_ignored_outputs_still_allow_pass(self):
        result = self.during_analysis("mkdir target\ntouch target/Generated.java docs.txt")
        self.assertEqual(0, result.returncode)
        self.assert_status("PASS")

    def run_with_change(self, command, *, reactor=True):
        """Change a temporary repository inside an otherwise successful invocation."""
        self.java_setup(reactor=reactor)
        baseline = self.invoke("run.sh")
        self.assertEqual(0, baseline.returncode)
        self.assert_status("PASS")
        first = self.receipt.read_bytes()
        manifest = self.target / "source-files.tsv"
        original = manifest.read_bytes()
        wrapper = self.root / "mvnw"
        wrapper.write_text('#!/bin/sh\nset -eu\ncd "$(dirname "$0")"\n' + command + '\n')
        result = self.invoke("run.sh")
        self.assertEqual(original, manifest.read_bytes())
        self.assertFalse(list(self.target.glob("postflight.*")))
        return result, first

    def test_reactor_java_drift_after_success_fails_analysis(self):
        result, _ = self.run_with_change("echo 'class Changed {}' > Main.java")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_POSTFLIGHT_CONTENT_DRIFT", result.stderr)
        self.assert_status("FAIL")

    def test_reactor_pom_loss_after_success_fails_analysis(self):
        result, _ = self.run_with_change("rm pom.xml")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_POSTFLIGHT_CONTENT_DRIFT", result.stderr)
        self.assert_status("FAIL")

    def test_external_envelope_source_addition_fails_analysis(self):
        result, _ = self.run_with_change("echo 'class Added {}' > Added.java", reactor=False)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_POSTFLIGHT_CONTENT_DRIFT", result.stderr)
        self.assert_status("FAIL")

    def test_incomplete_postflight_cannot_publish_success(self):
        # Trigger the failure from the wrapper, after a healthy preflight.
        control = self.bin / "find"
        system_find = shutil.which("find")
        self.assertIsNotNone(system_find)
        control.write_text('#!/bin/sh\nif test -f "$1/break-scan"; then exit 1; fi\n'
                           'exec "' + system_find + '" "$@"\n')
        control.chmod(0o755)
        result, _ = self.run_with_change("touch break-scan")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_SOURCE_SCAN_FAILED", result.stderr)
        self.assert_status("FAIL")

    def test_replaced_inventory_cannot_publish_success(self):
        result, _ = self.run_with_change("rm .m3/atomize-patternize/inventory.tsv")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_POSTFLIGHT_INVENTORY_DRIFT", result.stderr)
        self.assert_status("FAIL")

    def test_removed_manifest_cannot_publish_success(self):
        self.java_setup()
        wrapper = self.root / "mvnw"
        wrapper.write_text('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\n'
                           'rm .m3/target/atomize-patternize/source-files.tsv\n')
        result = self.invoke("run.sh")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("M3_POSTFLIGHT_MANIFEST_DRIFT", result.stderr)
        self.assert_status("FAIL")

    def test_out_of_scope_output_preserves_receipt(self):
        result, first = self.run_with_change("mkdir -p target; touch report.txt target/Generated.java")
        self.assertEqual(0, result.returncode)
        self.assert_status("PASS")
        self.assertEqual(first, self.receipt.read_bytes())

    def test_wrapper_failure_keeps_its_exit_even_after_drift(self):
        result, _ = self.run_with_change("rm Main.java\nexit 31")
        self.assertEqual(31, result.returncode)
        self.assert_status("FAIL")


if __name__ == "__main__":
    unittest.main(verbosity=2)
