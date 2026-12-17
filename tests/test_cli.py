import os
import subprocess
import sys
import tempfile
import unittest


def run_cli(args, env=None):
    full_env = dict(os.environ)
    if env:
        full_env.update(env)
    return subprocess.run(
        [sys.executable, "-m", "rental_cli"] + args,
        env=full_env,
        capture_output=True,
        text=True,
    )


class CliTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.env = {"RENTAL_CLI_DATA_DIR": self.dir}

    def test_add_message_then_list_shows_it(self):
        result = run_cli(["add-message", "--landlord", "Ms. Landlord",
                          "--text", "Ceiling is leaking.", "--direction", "in"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = run_cli(["list"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Ceiling is leaking.", result.stdout)
        self.assertIn("Ms. Landlord", result.stdout)

    def test_add_payment(self):
        result = run_cli(["add-payment", "--amount", "1200", "--date", "2026-10-01",
                          "--note", "October rent"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Added entry id 1", result.stdout)

    def test_add_deposit(self):
        result = run_cli(["add-deposit", "--amount", "800", "--note", "Security deposit"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_add_repair(self):
        result = run_cli(["add-repair", "--description", "Fix latch", "--status", "open"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_invalid_amount_fails(self):
        result = run_cli(["add-payment", "--amount", "abc"], env=self.env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("error", result.stderr.lower())

    def test_empty_text_fails(self):
        result = run_cli(["add-message", "--landlord", "L", "--text", ""], env=self.env)
        self.assertNotEqual(result.returncode, 0)

    def test_export_creates_csv(self):
        run_cli(["add-message", "--landlord", "L", "--text", "t"], env=self.env)
        out = os.path.join(self.dir, "records.csv")
        result = run_cli(["export", "--output", out], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(os.path.exists(out))
        with open(out, "r", encoding="utf-8") as handle:
            content = handle.read()
        self.assertIn("id,type", content)
        self.assertIn("t", content)

    def test_list_type_filter(self):
        run_cli(["add-payment", "--amount", "10"], env=self.env)
        run_cli(["add-message", "--landlord", "L", "--text", "t"], env=self.env)
        result = run_cli(["list", "--type", "message"], env=self.env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("t", result.stdout)
        self.assertNotIn("10", result.stdout)


if __name__ == "__main__":
    unittest.main()
