"""Exact house edge of craps line bets backed with free odds.

Every probability comes from the 36 outcomes of two dice and every result is a
fractions.Fraction. Amounts are in units of the flat (line) bet.
"""
import argparse
import math
from fractions import Fraction

POINTS = (4, 5, 6, 8, 9, 10)
SIDES = ("pass", "come", "dontpass", "dontcome")
# chance of each total with two fair dice
ROLL = {t: Fraction(6 - abs(t - 7), 36) for t in range(2, 13)}
# payout of the odds bet on the pass/come side; the don't side is the inverse
TRUE_ODDS = {4: Fraction(2), 10: Fraction(2), 5: Fraction(3, 2),
             9: Fraction(3, 2), 6: Fraction(6, 5), 8: Fraction(6, 5)}


def parse_odds(text):
    """'10' or '10x' -> same multiple on every point.
    '3-4-5' or '3-4-5x' -> multiples for 4/10, 5/9 and 6/8."""
    raw = str(text).strip().lower().removesuffix("x")
    parts = [Fraction(p) for p in raw.split("-")]
    if len(parts) == 1:
        parts *= 3
    if len(parts) != 3 or min(parts) < 0:
        raise ValueError(f"bad odds: {text!r} (use 2, 100x or 3-4-5x)")
    four, five, six = parts
    return {4: four, 10: four, 5: five, 9: five, 6: six, 8: six}


def outcomes(side, odds="0"):
    """List of (probability, net result, total staked) for one line bet.

    On the don't side an "Nx" limit caps what the odds bet can WIN at N flat
    bets, so the amount laid is N times 2, 1.5 or 1.2 depending on the point.
    """
    if side not in SIDES:
        raise ValueError(f"side must be one of {SIDES}")
    dont = side.startswith("dont")
    multiple = parse_odds(odds)
    result = []
    for total, p in ROLL.items():
        if total in (7, 11):
            result.append((p, -1 if dont else 1, 1))
        elif total in (2, 3):
            result.append((p, 1 if dont else -1, 1))
        elif total == 12:
            result.append((p, 0 if dont else -1, 1))  # don't bets push
        else:
            seven_first = ROLL[7] / (ROLL[7] + ROLL[total])
            point_first = 1 - seven_first
            m = multiple[total]
            if dont:
                laid = m * TRUE_ODDS[total]
                result.append((p * seven_first, 1 + m, 1 + laid))
                result.append((p * point_first, -1 - laid, 1 + laid))
            else:
                result.append((p * point_first, 1 + m * TRUE_ODDS[total], 1 + m))
                result.append((p * seven_first, -1 - m, 1 + m))
    return result


def analyze(side, odds="0"):
    rows = outcomes(side, odds)
    mean = sum(p * net for p, net, _ in rows)
    staked = sum(p * stake for p, _, stake in rows)
    variance = sum(p * (net - mean) ** 2 for p, net, _ in rows)
    return {
        "loss": -mean,              # expected loss per 1 unit flat bet
        "staked": staked,           # average total put down, odds included
        "edge": -mean / staked,     # combined house edge
        "sd": math.sqrt(variance),  # standard deviation, in flat bets
    }


TABLE_ODDS = ("0", "1", "2", "3", "3-4-5", "5", "10", "20", "50", "100")


def label(odds):
    return "no odds" if odds == "0" else f"{odds}x"


def pct(value):
    return f"{float(value) * 100:.3f}%"


def table():
    lines = [
        "| Odds | Pass / come edge | Exact | Don't pass / don't come edge | Exact |",
        "|---|---|---|---|---|",
    ]
    for odds in TABLE_ODDS:
        a, b = analyze("pass", odds)["edge"], analyze("dontpass", odds)["edge"]
        lines.append(f"| {label(odds)} | {pct(a)} | {a} | {pct(b)} | {b} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Craps free odds calculator")
    ap.add_argument("--side", choices=SIDES, default="pass")
    ap.add_argument("--odds", default="3-4-5", help="2, 100x, 3-4-5x ...")
    ap.add_argument("--bet", type=float, default=10.0, help="flat bet")
    ap.add_argument("--table", action="store_true", help="print the markdown table")
    args = ap.parse_args(argv)
    if args.table:
        print(table(), end="")
        return
    if not (args.bet > 0 and math.isfinite(args.bet)):
        ap.error("--bet must be a positive number")
    try:
        r = analyze(args.side, args.odds)
    except (ValueError, ZeroDivisionError) as err:
        ap.error(str(err))
    odds = args.odds.lower().removesuffix("x")
    print(f"Bet: {args.side}, {label(odds)}, flat bet {args.bet:.2f}")
    print(f"Average total staked:  {float(r['staked']) * args.bet:.2f}")
    print(f"Expected loss per bet: {float(r['loss']) * args.bet:.4f}")
    print(f"Combined house edge:   {pct(r['edge'])} ({r['edge']})")
    print(f"Standard deviation:    {r['sd'] * args.bet:.2f}")


if __name__ == "__main__":
    main()
