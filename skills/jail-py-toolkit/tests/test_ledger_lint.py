import unittest
from _helper import run


GOOD = ("NODE a | STATUS: verified | DEPS: - | ARTIFACT: out/a.md | GATE: AUTO | TRY: 1 | JUDGE: self\n"
        "TRACE a | TRY: 1 | MODEL: fast | EFFORT: med | TOKENS: 1500 | MS: 4200 | CALLS: 2\n")


class TestLedgerLint(unittest.TestCase):
    def test_selftest(self):
        rc, out, err = run("ledger-lint.py", "--selftest")
        self.assertEqual(rc, 0, out + err)

    def test_pass_and_fail(self):
        self.assertEqual(run("ledger-lint.py", "-", "--final", stdin=GOOD)[0], 0)
        bad = GOOD.replace("JUDGE: self", "JUDGE: self | GATE: PER-ACTION")
        rc, out, _ = run("ledger-lint.py", "-", "--final", stdin=bad)
        self.assertEqual(rc, 1)
        self.assertIn("without an approved GATE-RECORD", out)

    def test_no_records(self):
        self.assertEqual(run("ledger-lint.py", "-", stdin="just prose\n")[0], 2)


class TestLedgerReport(unittest.TestCase):
    def test_totals(self):
        rc, out, _ = run("ledger-report.py", "-", "--json", stdin=GOOD)
        self.assertEqual(rc, 0)
        import json
        r = json.loads(out)
        self.assertEqual(r["totals"]["tokens"], 1500)
        self.assertEqual(r["totals"]["attempts"], 1)
        self.assertEqual(r["most_expensive"], "a")

    def test_open_pause_and_untraced(self):
        text = GOOD + "NODE b | STATUS: verified | DEPS: a | ARTIFACT: b.md | GATE: AUTO | TRY: 1 | JUDGE: self\n" \
               "PAUSE p1 | ASK: ship it? | FOR: gate=email\n"
        rc, out, _ = run("ledger-report.py", "-", stdin=text)
        self.assertEqual(rc, 0)
        self.assertIn("open PAUSE p1", out)
        self.assertIn("no TRACE line", out)

    def test_empty(self):
        self.assertEqual(run("ledger-report.py", "-", stdin="nothing\n")[0], 2)


if __name__ == "__main__":
    unittest.main()
