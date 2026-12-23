import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parent.parent / "vibe_audit.py"


class VibeAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import importlib.util

        spec = importlib.util.spec_from_file_location("vibe_audit", MODULE_PATH)
        cls.audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.audit)

    def finding(self, severity="INFO", status="FAIL"):
        return self.audit.Finding(
            id="test",
            category="test",
            title="Test finding",
            severity=severity,
            status=status,
            detail="test detail",
            remediation="test remediation",
        )

    def test_compute_score_all_pass(self):
        findings = [
            self.finding("CRITICAL", "PASS"),
            self.finding("HIGH", "PASS"),
            self.finding("MEDIUM", "PASS"),
            self.finding("LOW", "PASS"),
            self.finding("INFO", "PASS"),
        ]
        self.assertEqual(self.audit.compute_score(findings), (100, "A"))

    def test_compute_score_deductions_and_skip(self):
        findings = [
            self.finding("CRITICAL"),
            self.finding("HIGH"),
            self.finding("MEDIUM"),
            self.finding("LOW"),
            self.finding("INFO"),
            self.finding("CRITICAL", "SKIP"),
        ]
        self.assertEqual(self.audit.compute_score(findings), (72, "C"))

    def test_compute_score_floor_and_grade_thresholds(self):
        self.assertEqual(
            self.audit.compute_score([self.finding("CRITICAL")] * 10),
            (0, "F"),
        )

        def findings_for_deduction(total):
            severities = []
            for value, severity in ((15, "CRITICAL"), (8, "HIGH"), (4, "MEDIUM"), (1, "LOW")):
                count, total = divmod(total, value)
                severities.extend([severity] * count)
            self.assertEqual(total, 0)
            return [self.finding(severity) for severity in severities]

        expected = ((10, "A"), (20, "B"), (35, "C"), (50, "D"), (51, "F"))
        for deduction, result in expected:
            with self.subTest(deduction=deduction):
                self.assertEqual(
                    self.audit.compute_score(findings_for_deduction(deduction))[1],
                    result,
                )

    def test_parse_sshd_config_comments_whitespace_and_case(self):
        config = """
            # ignored comment
            PoRt   2222
            PermitRootLogin   no   # trailing comment
            passwordauthentication yes

            HOSTKEY /etc/ssh/host_key
        """
        parsed = self.audit.parse_sshd_config(config)
        self.assertEqual(parsed["port"], "2222")
        self.assertEqual(parsed["permitrootlogin"], "no")
        self.assertEqual(parsed["passwordauthentication"], "yes")
        self.assertEqual(parsed["hostkey"], "/etc/ssh/host_key")

    def test_classify_exposed_ports(self):
        result = self.audit.classify_exposed_ports(
            "0.0.0.0:5432\n[::]:6379\n127.0.0.1:5432\n"
        )
        self.assertIn(("0.0.0.0", 5432, "PostgreSQL"), result)
        self.assertIn(("::", 6379, "Redis"), result)
        self.assertNotIn(("127.0.0.1", 5432, "PostgreSQL"), result)

    @unittest.skipUnless(os.name == "posix", "POSIX file permission bits required")
    def test_check_env_permissions(self):
        with tempfile.TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text("SECRET=value\n", encoding="utf-8")

            env_file.chmod(0o600)
            self.assertTrue(self.audit.check_env_permissions(str(env_file)))

            env_file.chmod(0o644)
            self.assertFalse(self.audit.check_env_permissions(str(env_file)))

    def run_cli(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(MODULE_PATH), *map(str, args)],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_json_and_html_outputs(self):
        with tempfile.TemporaryDirectory() as directory:
            json_path = Path(directory) / "report.json"
            html_path = Path(directory) / "report.html"
            result = self.run_cli(
                "--no-color",
                "--json",
                json_path,
                "--html",
                html_path,
                cwd=directory,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            data = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertIsInstance(data, dict)
            self.assertIn("findings", data)
            self.assertIn("score", data)

            html = html_path.read_text(encoding="utf-8")
            self.assertTrue(
                "<!DOCTYPE html>" in html or "<html" in html.lower(),
                "HTML output should contain a document declaration or html element",
            )

    def test_cli_only_fail(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("--only-fail", "--no-color", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_cli_root_dirs(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.run_cli("--root-dirs", directory, "--no-color", cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
