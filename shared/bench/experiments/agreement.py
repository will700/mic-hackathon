"""Baseline: the candidate that agrees most with the other three (mean share of matching pixels)."""
import numpy as np


def score(image, labels):
    return [np.mean([(labels[i] == labels[j]).mean() for j in range(4) if j != i]) for i in range(4)]
