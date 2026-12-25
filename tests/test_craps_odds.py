import unittest
from fractions import Fraction as F
from pathlib import Path

from craps_odds import POINTS, TRUE_ODDS, analyze, outcomes, parse_odds, table

ROOT = Path(__file__).resolve().parent.parent


class Edges(unittest.TestCase):
    def test_flat_bets(self):
        for side in ("pass", "come"):
            self.assertEqual(analyze(side)["edge"], F(7, 495))
        for side in ("dontpass", "dontcome"):
            self.assertEqual(analyze(side)["edge"], F(3, 220))

    def test_pass_win_probability(self):
        self.assertEqual(sum(p for p, net, _ in outcomes("pass") if net > 0), F(244, 495))

    def test_twelve_pushes_on_dont(self):
        self.assertEqual(sum(p for p, net, _ in outcomes("dontpass") if net == 0), F(1, 36))
        # leaving pushes out of the denominator gives the other published figure
        self.assertEqual(F(3, 220) / (1 - F(1, 36)), F(27, 1925))

    def test_odds_bet_has_no_edge(self):
        for point in POINTS:
            win = F(6 - abs(point - 7), 36)
            win = win / (win + F(1, 6))
            self.assertEqual(win * TRUE_ODDS[point] - (1 - win), 0)

    def test_combined_edges(self):
        self.assertEqual(analyze("pass", "1")["edge"], F(7, 825))
        self.assertEqual(analyze("pass", "3-4-5x")["edge"], F(7, 1870))
        self.assertEqual(analyze("dontpass", "1")["edge"], F(3, 440))
        self.assertEqual(analyze("dontpass", "3-4-5")["edge"], F(3, 1100))

    def test_closed_form_and_constant_loss(self):
        for n in range(1, 101):
            p, d = analyze("pass", str(n)), analyze("dontpass", str(n))
            self.assertEqual(p["edge"], F(7, 495) / (1 + F(2 * n, 3)))
            self.assertEqual(d["edge"], F(3, 220) / (1 + n))
            self.assertEqual((p["loss"], d["loss"]), (F(7, 495), F(3, 220)))

    def test_bad_input(self):
        for bad in ("-1", "3-4", "abc", "1-2-3-4"):
            with self.assertRaises(ValueError):
                parse_odds(bad)
        with self.assertRaises(ValueError):
            analyze("field")

    def test_published_tables_match_code(self):
        self.assertEqual((ROOT / "TABLE.md").read_text(), table())
        self.assertIn(table(), (ROOT / "README.md").read_text())


if __name__ == "__main__":
    unittest.main()
