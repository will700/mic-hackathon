"""Baseline: the opposite bet, the candidate that agrees least with the other three (a human edit moves it away)."""
from agreement import score as _agree


def score(image, labels):
    return [-s for s in _agree(image, labels)]
