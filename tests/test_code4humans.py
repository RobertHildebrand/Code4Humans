"""Exercise the preservation checks and the example, including plausible errors."""

from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "examples" / "dikin"
TOOLS = ROOT / "skills" / "code4humans" / "scripts"
sys.path[:0] = [str(DEMO), str(TOOLS)]

import check
import check_output
import check_source
import two_cuts


def run(*args, cwd=ROOT, data=None):
    return subprocess.run(args, cwd=cwd, input=data, text=True, capture_output=True, timeout=30)


class PythonSource(unittest.TestCase):
    def test_docstrings_and_layout(self):
        before = b"class A:\n async def f(self): return 1"
        after = b"'module'\nclass A:\n 'doc'\n async def f(self):\n  'doc'\n  return 1"
        check_source.check(before, after, Path("x.py"))

    def test_numeric_or_comparison_change(self):
        for candidate in (b"ok = x <= 1e-6", b"ok = x < 1e-8"):
            with self.subTest(candidate=candidate), self.assertRaises(ValueError):
                check_source.check(b"ok = x < 1e-6", candidate, Path("x.py"))

    def test_strings_outside_docstring_positions_survive(self):
        with self.assertRaises(ValueError):
            check_source.check(b"x=0\n'one'", b"x=0\n'other'", Path("x.py"))

    def test_no_import(self):
        source = b"raise RuntimeError()"
        check_source.check(source, b"# never run\n" + source, Path("run.py"))

    def test_reject_uncompilable_input(self):
        with self.assertRaises(SyntaxError):
            check_source.check(b"return 1", b"return 1", Path("invalid.py"))

    def test_git_pin_detects_post_merge_regression(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def git(*args):
                result = run("git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                             "-c", "commit.gpgsign=false", *args, cwd=root)
                result.check_returncode()
                return result.stdout.strip()

            git("init", "-q")
            path = root / "x.py"
            path.write_text("x=1\n")
            git("add", "x.py")
            git("commit", "-qm", "original")
            pin = git("rev-parse", "HEAD")
            cli = [sys.executable, str(TOOLS / "check_source.py"), "--require-change", "git"]
            self.assertNotEqual(run(*cli, pin, "x.py", cwd=root).returncode, 0)
            path.write_text("# better explanation\nx = 1\n")
            run(*cli, pin, "x.py", cwd=root).check_returncode()
            self.assertNotEqual(run(*cli, "HEAD", "x.py", cwd=root).returncode, 0)
            path.write_text("x = 2\n")
            git("commit", "-qam", "changed value")
            self.assertIn("AST changed", run(*cli, pin, "x.py", cwd=root).stderr)

    def test_same_file(self):
        path = str(DEMO / "before.py")
        result = run(sys.executable, str(TOOLS / "check_source.py"), "pair", path, path)
        self.assertIn("same file", result.stderr)


@unittest.skipUnless(shutil.which("clang++"), "Clang needed for C++ checks")
class CppSource(unittest.TestCase):
    def test_comment_only(self):
        check_source.check((DEMO / "before.cpp").read_bytes(),
                           (DEMO / "after.cpp").read_bytes(), DEMO / "after.cpp")

    def test_change_sign(self):
        with self.assertRaisesRegex(ValueError, "token"):
            check_source.check(b"int v=-2;", b"int v=+2;", Path("x.cpp"))

    def test_macro_depends_on_line(self):
        with self.assertRaisesRegex(ValueError, "token"):
            check_source.check(b"int n=__LINE__;", b"\nint n=__LINE__;", Path("x.cpp"))


class Output(unittest.TestCase):
    def test_exact_decimals(self):
        with self.assertRaises(ValueError):
            check_output.compare(check_output.load("1.00000000000000000001"),
                                 check_output.load("1.0"))

    def test_tolerances(self):
        check_output.compare(check_output.load("0.0"), check_output.load("0.01"), absolute=F(1,100))
        check_output.compare(check_output.load("100.0"), check_output.load("101.0"), relative=F(1,100))
        with self.assertRaisesRegex(ValueError, "score"):
            check_output.compare(check_output.load('{"score":[0.0]}'),
                                 check_output.load('{"score":[0.011]}'), absolute=F(1,100))

    def test_floats_only_and_structure(self):
        for a, b in [(True, 1), (1, 2), (1, "1"), ([], [1]), ({"x": 1}, {"y": 1})]:
            with self.subTest(a=a, b=b), self.assertRaises(ValueError):
                check_output.compare(a, b, absolute=10)

    def test_reject_ambiguous_input(self):
        for data in ('{"a":1, "a":1}', "NaN", "Infinity", "-Infinity"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                check_output.load(data)


class Dikin(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads((DEMO / "expected.json").read_text())

    def test_real_cli(self):
        result = run(sys.executable, str(DEMO / "verify_cli.py"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("negative control rejected", result.stdout)
        self.assertIn("bound 5/2", result.stdout)

    def test_bound_witnesses(self):
        self.assertEqual(list(check.integer_points()), [(6,0,0), (5,0,1), (4,1,1)])
        self.assertEqual(check.verify(self.rows), [2, F(5,2)])

    def test_valid_but_weaker_cut_fails_bound(self):
        self.rows[0]["cut"][2] += 1
        with self.assertRaisesRegex(ValueError, "upper bound"):
            check.verify(self.rows)

    def test_negative_slope(self):
        self.assertEqual(two_cuts.coefficient(F(-1,9), F(7,9)), F(1,2))

    def test_integral_row_and_alternative_multiplier(self):
        self.assertIsNone(two_cuts.cut(0,9)["cut"])
        self.assertEqual(two_cuts.cut(0,4)["cut"], [1,-1,0])
        self.assertEqual(two_cuts.cut(0,2)["cut"], [2,1,3])

    def test_transcript_drift(self):
        self.rows[1]["slopes"][1] = "1/9"
        self.assertEqual(check.verify(self.rows), [2, F(5,2)])
        cli = run(sys.executable, str(TOOLS / "check_output.py"), str(DEMO / "expected.json"),
                  "-", data=json.dumps(self.rows))
        self.assertNotEqual(cli.returncode, 0)
        self.assertIn("slopes", cli.stderr)


if __name__ == "__main__":
    unittest.main()
