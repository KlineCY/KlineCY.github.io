import csv
import itertools
import math
import subprocess
import sys
from collections import Counter
from pathlib import Path

source = Path(__file__).resolve().parents[1] / "quant/research-links"
sys.path.insert(0, str(source))
from research_examples import EXAMPLES, evaluate


def close(a, b):
    assert len(a) == len(b), (a, b)
    assert all(math.isclose(x, y, rel_tol=1e-11, abs_tol=1e-12)
               for x, y in zip(a, b)), (a, b)


def check_invariants(method, inputs, result):
    if method == "covariance":
        w, curvature, sensitivity = result
        a, b, c, gamma = inputs
        close([2 * curvature * w], [(1 - gamma) * (b - a) + curvature])
        step = 1e-6
        upper = evaluate(method, (a, b, c + step, gamma))[0]
        lower = evaluate(method, (a, b, c - step, gamma))[0]
        assert math.isclose(sensitivity, (upper - lower) / (2 * step), abs_tol=2e-9)
    elif method == "brier":
        raw, grouped, uncertainty, resolution, reliability, correction = result
        close([raw, grouped], [grouped + correction, uncertainty - resolution + reliability])
        assert min(raw, grouped, uncertainty, resolution, reliability) >= -1e-12
    elif method == "butterfly":
        mid, cost, *weights = result
        low, peak, high = inputs[:3]
        for s, expected in ((low - 2, 0), (low, 0), ((low + peak) / 2, .5),
                            (peak, 1), ((peak + high) / 2, .5), (high, 0), (high + 2, 0)):
            close([sum(w * max(s - k, 0) for w, k in zip(weights, inputs[:3]))], [expected])
        assert cost >= mid - 1e-12
    elif method == "rebalance":
        trade, _, objective, gain = result
        target, curvature, buy, sell = inputs
        close([objective + gain], [curvature / 2 * target**2])
        derivative = curvature * (trade - target)
        if trade == 0:
            assert -buy - 1e-12 <= derivative <= sell + 1e-12
        else:
            close([derivative], [-buy if trade > 0 else sell])
    elif method == "spread":
        effective, realized, movement, waiting, cost = result
        close([effective, cost], [realized + movement + waiting, effective * inputs[-1] / 2])
    elif method == "vintage":
        initial, later, difference, action, *contributions = result
        close([later - initial, difference], [difference, sum(contributions)])
        assert action in (-1, 0, 1)
    elif method == "block":
        observed, tail, count, probability = result
        distribution = Counter({0: 1})
        for value in inputs:
            next_distribution = Counter()
            for total, weight in distribution.items():
                next_distribution[total - value] += weight
                next_distribution[total + value] += weight
            distribution = next_distribution
        close([observed, tail, count, probability], [
            abs(sum(inputs)), sum(w for t, w in distribution.items() if abs(t) >= observed),
            sum(distribution.values()), tail / count,
        ])
    elif method == "interaction":
        baseline, band, revised, revised_band, interaction = result
        close([interaction], [(revised_band - band) - (revised - baseline)])
        if inputs[1] == inputs[2] == 0:
            close([baseline, revised], [band, revised_band])
        if inputs[3::3] == inputs[4::3]:
            close([baseline, band, interaction], [revised, revised_band, 0])


def main():
    executable = Path(sys.argv[1]).resolve()
    expected = {row[0]: list(map(float, row[1:])) for row in
                csv.reader((source / "example-results.csv").read_text().splitlines())}
    published = {row[0]: tuple(map(float, row[1:])) for row in
                 [line.split() for line in (source / "example-inputs.txt").read_text().splitlines()]}
    assert published == EXAMPLES
    assert expected.keys() == published.keys()
    for method, inputs in published.items():
        close(expected[method], evaluate(method, inputs))

    cases = list(published.items())
    grid = itertools.product
    cases += [("covariance", args) for args in grid([1, 4], [2, 5], [-.8, 0, .8], [0, .25, .6, 1])]
    cases += [("brier", (p, 0, 1, q, 1, 1, .7, y, 2))
              for p, q, y in grid([0, .15, .4], [.5, .75, 1], [0, 1])]
    cases += [("butterfly", (90, 90 + left, 90 + left + right, 16, 10, 3,
                            16 + spread, 10 + spread, 3 + spread))
              for left, right, spread in grid([1, 10, 16], [2, 12, 24], [0, .4, 2])]
    cases += [("rebalance", args) for args in grid([-.4, -.05, 0, .02, .7], [.5, 2], [0, .04], [0, .1])]
    cases += [("spread", (side, 101, 100, fill, later, quantity))
              for side, fill, later, quantity in grid([-1, 1], [99, 100, 101], [98, 100, 103], [1, 400])]
    cases += [("vintage", (threshold, intercept, 2, 2, revision, -1, 1, 1.5))
              for threshold, intercept, revision in grid([0, 1, 3], [-2, 0, 1], [1, 2, 3])]
    cases += [("block", args) for args in grid([-2, 0, 1], [0, 1], [-2, 0, 3], [0, 1, 4])]
    cases += [("interaction", (k, buy, sell, .03, .08, .04, -.04, .04, -.07, .12, .09, ret))
              for k, buy, sell, ret in grid([.5, 2, 6], [0, .04], [0, .10], [-.02, 0, .02])]
    cases.append(("interaction", (2, .04, .10, .03, .03, .04, -.04, -.04, -.07)))

    payload = "\n".join(" ".join(map(str, (method, *args))) for method, args in cases)
    rows = subprocess.run([str(executable)], input=payload + "\n", text=True,
                          capture_output=True, check=True).stdout.splitlines()
    assert len(rows) == len(cases)
    count = 0
    for (method, inputs), row in zip(cases, csv.reader(rows)):
        assert row[0] == method
        actual = list(map(float, row[1:]))
        close(actual, evaluate(method, inputs))
        check_invariants(method, inputs, actual)
        count += len(actual)
    for bad in ["covariance 1 1 1 0", "brier 1 2 0", "butterfly 1 1 2 0 0 0 1 1 1",
                "rebalance 1 0 2 3", "spread 0 3 4 5 6 1", "vintage 1 2 3", "block 2.1",
                "block", "block inf", "block 1x", "unknown 1 2"]:
        assert subprocess.run([str(executable)], input=bad + "\n", text=True,
                              capture_output=True).returncode != 0, bad
    print(f"{len(cases)} paired calculations, {count} output values, and 11 rejected inputs")


if __name__ == "__main__":
    main()
