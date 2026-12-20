#!/usr/bin/env python3
"""Score a Arabic listing check from four area scores.

Usage:
  python3 score.py 18 20 15 14

Areas, in order: Arabic search and language (max 25),
trust and checkout (max 30), Local fit (max 25), page clarity (max 20).
"""

import sys

MAXIMA = (25, 30, 25, 20)
LABELS = (
    "Arabic search and language",
    "Trust and checkout",
    "Local fit",
    "Page clarity",
)


def verdict(total: int) -> str:
    if total >= 80:
        return "Ready for a small paid test"
    if total >= 60:
        return "Fix trust gaps before scaling spend"
    if total >= 40:
        return "Fix before spending"
    return "Do not launch in this form"


def main(argv: list[str]) -> int:
    if len(argv) != 5:
        print(__doc__.strip())
        return 2
    try:
        scores = [int(value) for value in argv[1:]]
    except ValueError:
        print("Scores must be whole numbers.")
        return 2
    for label, score, maximum in zip(LABELS, scores, MAXIMA):
        if score < 0 or score > maximum:
            print(f"{label} must be between 0 and {maximum}.")
            return 2
    total = sum(scores)
    for label, score, maximum in zip(LABELS, scores, MAXIMA):
        print(f"{label}: {score}/{maximum}")
    print(f"Total: {total}/100")
    print(f"Verdict: {verdict(total)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
