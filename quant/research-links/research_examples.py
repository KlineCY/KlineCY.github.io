"""Deterministic examples for the eight cross-disciplinary lessons."""

from itertools import product
from math import fsum


def covariance(a, b, c, shrink):
    """Return the unconstrained first weight, curvature and c sensitivity."""
    a_new = (1 - shrink) * a + shrink * (a + b) / 2
    b_new = (1 - shrink) * b + shrink * (a + b) / 2
    c_new = (1 - shrink) * c
    curvature = a_new + b_new - 2 * c_new
    return ((b_new - c_new) / curvature, curvature,
            (1 - shrink) * (b_new - a_new) / curvature**2)


def brier(rows):
    """Rows contain probability, binary outcome and a fixed bin ID."""
    groups = {}
    for prediction, outcome, group in rows:
        groups.setdefault(group, []).append((prediction, outcome))
    n = len(rows)
    overall = fsum(y for _, y, _ in rows) / n
    uncertainty = overall * (1 - overall)
    reliability = resolution = correction = 0.0
    for pairs in groups.values():
        count = len(pairs)
        average = fsum(p for p, _ in pairs) / count
        rate = fsum(y for _, y in pairs) / count
        reliability += count / n * (average - rate)**2
        resolution += count / n * (rate - overall)**2
        correction += fsum((p - average)**2 - 2 * (p - average) * (y - rate)
                           for p, y in pairs) / n
    raw = fsum((p - y)**2 for p, y, _ in rows) / n
    return raw, uncertainty - resolution + reliability, uncertainty, resolution, reliability, correction


def butterfly(strikes, bids, asks):
    """Return midpoint price, executable cost and signed leg quantities."""
    k1, k2, k3 = strikes
    left, right = 1 / (k2 - k1), 1 / (k3 - k2)
    legs = left, -(left + right), right
    midpoint = fsum(w * (bid + ask) / 2 for w, bid, ask in zip(legs, bids, asks))
    cost = fsum(w * (ask if w > 0 else bid) for w, bid, ask in zip(legs, bids, asks))
    return midpoint, cost, *legs


def rebalance(target, curvature, buy, sell):
    """Solve the one-period unconstrained scalar objective."""
    lower, upper = -sell / curvature, buy / curvature
    trade = target - min(max(target, lower), upper)
    cost = buy * max(trade, 0) + sell * max(-trade, 0)
    objective = curvature * (trade - target)**2 / 2 + cost
    gain = curvature * trade**2 / 2
    return trade, cost, objective, gain


def spread(side, price, arrival, fill, later, shares):
    """Return the signed spread terms and total one-sided cost."""
    effective = 2 * side * (price - arrival)
    realized = 2 * side * (price - later)
    movement = 2 * side * (later - fill)
    waiting = 2 * side * (fill - arrival)
    return effective, realized, movement, waiting, effective * shares / 2


def vintage(threshold, intercept, rows):
    """Freeze the fitted model. Rows contain weight, as-of value and later value."""
    initial = intercept + fsum(weight * known for weight, known, _ in rows)
    later = intercept + fsum(weight * revised for weight, _, revised in rows)
    contributions = [weight * (revised - known) for weight, known, revised in rows]
    return initial, later, fsum(contributions), int(later > threshold) - int(initial > threshold), *contributions


def block_test(totals):
    """Enumerate sign vectors for up to 20 bounded integer block totals."""
    count = 1 << len(totals)
    observed = abs(sum(totals))
    tail = sum(abs(sum(sign * total for sign, total in zip(signs, totals))) >= observed
               for signs in product((-1, 1), repeat=len(totals)))
    return observed, tail, count, tail / count


def unpack_rows(values):
    return list(zip(values[::3], values[1::3], values[2::3]))


def interaction(curvature, buy, sell, rows):
    """Return the four net ledgers and the interaction."""
    totals = []
    for version, use_band in product((0, 1), (False, True)):
        position = 0.0
        cash_flows = []
        for row in rows:
            target = row[version]
            trade = target - position
            if use_band:
                trade = rebalance(trade, curvature, buy, sell)[0]
            position += trade
            cost = buy * max(trade, 0) + sell * max(-trade, 0)
            cash_flows.append(position * row[2] - cost)
        totals.append(fsum(cash_flows))
    baseline, band, revised, revised_band = totals
    return *totals, (revised_band - band) - (revised - baseline)


def evaluate(method, values):
    if method == "covariance":
        return covariance(*values)
    if method == "brier":
        return brier(unpack_rows(values))
    if method == "butterfly":
        return butterfly(values[:3], values[3:6], values[6:9])
    if method == "rebalance":
        return rebalance(*values)
    if method == "spread":
        return spread(*values)
    if method == "vintage":
        return vintage(values[0], values[1], unpack_rows(values[2:]))
    if method == "block":
        return block_test([int(value) for value in values])
    if method == "interaction":
        return interaction(*values[:3], unpack_rows(values[3:]))
    raise ValueError(method)


EXAMPLES = {
    "covariance": (1, 4, 1.8, 0.5),
    "brier": (0.1, 0, 0, 0.3, 1, 0, 0.6, 0, 1, 0.8, 1, 1),
    "butterfly": (90, 100, 120, 14, 9, 0.5, 16, 11, 1.5),
    "rebalance": (-0.08, 2, 0.04, 0.10),
    "spread": (1, 101, 100, 100.25, 100.75, 400),
    "vintage": (1.7, 0, 1.5, 2, 1.8, -1, 1, 1.2),
    "block": (3, 2, 1, 0),
    "interaction": (2, .04, .10, .03, .08, .04, -.04, .04, -.07, .12, .09, .02),
}

if __name__ == "__main__":
    for name, inputs in EXAMPLES.items():
        print(name, *[format(value, ".12g") for value in evaluate(name, inputs)], sep=",")
