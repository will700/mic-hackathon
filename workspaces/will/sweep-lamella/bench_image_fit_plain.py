"""Bench experiment: the plain image-fit check (no boundary penalty). See bench_image_fit.py."""
from bench_image_fit import score as _score


def score(image, labels):
    return _score(image, labels, lam=0)
