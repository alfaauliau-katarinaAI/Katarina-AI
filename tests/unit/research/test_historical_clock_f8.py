"""Fixed synthetic challenge matrix; run as a module to print trial-level receipts."""
from __future__ import annotations

import json
import math
import random
import unittest

from katarina.research.historical_clock_v2 import Feed, _midranks, _robust_duel, diagnose
from tests.unit.research import test_historical_clock_v2 as fixtures


def trials():
    for seed in (42, 73, 109):
        fixture = fixtures.ClockTests()
        fixture.setUp()
        try:
            for volatility, offset in ((.0001, -3), (.001, 2), (.004, 5)):
                fixture.context = fixture.walk(fixture.start - 16 * 3600, 56 * 12, seed, volatility)
                fixture.rows = [r for r in fixture.context if fixture.start <= r[0] < fixture.start + 86400]
                # Independent bounded multiplicative quote noise on the reference levels.
                rng = random.Random(seed + 1)
                reference = []
                for t, *prices in fixture.reference(offset):
                    factor = math.exp(rng.uniform(-.02, .02) * volatility)
                    reference.append([t, *[p * factor for p in prices]])
                for gap in (False, True):
                    rows = [r for i, r in enumerate(reference) if not gap or i % 71 != 0]
                    yield ("normal", seed, volatility, gap, offset), diagnose(
                        *fixture.inputs(ref_rows=rows, offset=offset))["body"]
            fixture.context = fixture.walk(fixture.start - 16 * 3600, 56 * 12, seed)
            fixture.rows = [r for r in fixture.context if fixture.start <= r[0] < fixture.start + 86400]
            for count in (1, 2, 4, 8, 12, 20):
                for amplitude, spacing in ((.015, 18), (.025, 9)):
                    raw = [[r[0] + 7200, *r[1:]] for r in fixture.rows]
                    ref = fixture.reference()
                    # First 12 positions at seed42 reproduce the audit exactly.
                    for j in range(count):
                        k = (40 + (seed - 42) % 13 + j * spacing) % 286
                        index = (raw[k][0] - 7 * 3600 - ref[0][0]) // 300
                        for rows, i in ((raw, k), (ref, index)):
                            rows[i] = [rows[i][0], *[v * math.exp(amplitude) for v in rows[i][1:]]]
                    yield ("attack", seed, count, amplitude, 2), diagnose(*fixture.inputs(raw, ref))["body"]
        finally:
            fixture.doCleanups()


class DistributedPulseTests(unittest.TestCase):
    def test_matrix(self):
        for case, body in trials():
            with self.subTest(case=case):
                if case[0] == "normal":
                    self.assertEqual((body["diagnostic"], body["winner_offset"]), ("PASS", case[-1]))
                elif body["diagnostic"] == "PASS":
                    self.assertEqual(body["winner_offset"], case[-1])
                else:
                    self.assertEqual(body["observed"], [])

    def test_gates_on_common_rows(self):
        rng = random.Random(182)
        x = [rng.uniform(-1, 1) for _ in range(288)]
        z = [rng.uniform(-1, 1) for _ in x]
        times = list(range(0, 86400, 300))
        window = Feed("ValetaxIntl-Live2", "EURUSD.vx", "raw", 5, 0, 86400, "")
        self.assertEqual(_midranks([3., 1., 3., 2.]), [2.5, 0., 2.5, 1.])
        # Sign errors on small returns can evade both Pearson and rank checks.
        y = [-v if abs(v) < .24 else v for v in x]
        self.assertEqual(_robust_duel(window, times, x, y, z)[0], "DIRECTION_DISAGREEMENT")
        # Same rank and sign throughout, but a small subset controls covariance.
        large = [v * 100 if i % 16 == 0 else v for i, v in enumerate(x)]
        self.assertEqual(_robust_duel(window, times, large, large, z)[0], "CONCENTRATED_INFLUENCE")
        # Local reversal in a quieter quarter of the day.
        small = [v * .05 if i < 72 else v for i, v in enumerate(x)]
        local = [v * (-1 if i < 72 and i % 2 else 1) for i, v in enumerate(small)]
        self.assertEqual(_robust_duel(window, times, small, local, z)[0], "BLOCK_INCONSISTENT")
        self.assertEqual(_robust_duel(window, times[72:], x[72:], x[72:], z[72:])[0],
                         "INSUFFICIENT_BLOCK_SUPPORT")
        # Independently construct the joint mask, including zeros on different feeds.
        x[0], z[1] = 0., 0.
        reason, evidence = _robust_duel(window, times, x, x, z)
        self.assertEqual(reason, "PASS")
        keep = range(2, 288)
        drop = set(sorted(keep, key=lambda i: -abs(x[i]))[:5])
        drop.update(sorted(keep, key=lambda i: -abs(z[i]))[:5])
        from statistics import correlation
        common = [i for i in keep if i not in drop]
        self.assertEqual(evidence["trimmed_common"], len(common))
        self.assertAlmostEqual(float(evidence["trimmed_rival"]),
                               correlation([x[i] for i in common], [z[i] for i in common]))


if __name__ == "__main__":
    for case, body in trials():
        winner = next((c for c in body["candidates"] if c["offset"] == body["winner_offset"]), {})
        print(json.dumps([case, body["diagnostic"], body["winner_offset"], winner.get("r"),
                          winner.get("r_trimmed")]))
