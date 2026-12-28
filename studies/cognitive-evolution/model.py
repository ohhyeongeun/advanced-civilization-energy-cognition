"""Illustrative models, not empirical species scores. Python 3.10+, stdlib."""
import csv
import math
import sys


def fitness(x, A, c, d):
    return A * math.log1p(x) - c * x - d * x * x / 2


def optimum(A, c, d, budget):
    if not all(math.isfinite(v) for v in (A, c, d, budget)):
        raise ValueError('finite parameters required')
    if A < 0 or c <= 0 or d < 0 or budget < 0:
        raise ValueError('require A>=0, c>0, d>=0, budget>=0')
    if A <= c or budget == 0:
        return 0.0
    if d == 0:
        return min(budget, A / c - 1)
    # Rationalized positive quadratic root, avoiding cancellation near A=c.
    return min(budget, 2 * (A - c) / (c + d + math.sqrt((c + d)**2 + 4*d*(A-c))))


def overlap(mu1, mu2, sigma):
    if not all(math.isfinite(v) for v in (mu1, mu2, sigma)) or sigma <= 0:
        raise ValueError('finite means and positive common SD required')
    return math.erfc(abs(mu1 - mu2) / (2 * math.sqrt(2) * sigma))


def probability_superior(mu1, mu2, sigma):
    if not all(math.isfinite(v) for v in (mu1, mu2, sigma)) or sigma <= 0:
        raise ValueError('finite means and positive common SD required')
    return 0.5 * math.erfc(-(mu1 - mu2) / (2 * sigma))


def rows():
    for A in (2, 4, 8):
        for c in (0.5, 1, 2):
            for d in (0, 0.5, 1):
                for budget in (1, 10):
                    x = optimum(A, c, d, budget)
                    yield ('fitness', A, c, d, budget, x, fitness(x, A, c, d), '', '', '')
    for gap in (0, 0.5, 1, 2, 3, 4):
        yield ('overlap', '', '', '', '', '', '', gap, overlap(gap, 0, 1), probability_superior(gap, 0, 1))


def main():
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('model','A','c','d','budget','x_star','fitness','standardized_gap','overlap','p_superior'))
    for row in rows():
        writer.writerow([format(v, '.9g') if isinstance(v, float) else v for v in row])


if __name__ == '__main__':
    main()
