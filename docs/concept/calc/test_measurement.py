"""段階 0 の測定記録。実機や通信路を使わない。"""
import unittest
from dataclasses import replace
from fractions import Fraction as F
from itertools import product

from measurement import Key, Reply, Trial


KEY = Key(1, 2, "U", "V", F(1, 4), F(0), "ticks")
ZERO = Reply(KEY, 100, "ok", 0)


def start(key=KEY):
    return Trial(key, 100, 110, -2, 2)


class MeasurementTest(unittest.TestCase):
    def test_zero_after_missing(self):
        trial = start()
        self.assertEqual(trial.receive(replace(ZERO, status="missing", raw=None)), "missing")
        self.assertIsNone(trial.value)
        self.assertEqual(trial.receive(ZERO), "ok")
        self.assertEqual(trial.value, 0)
        self.assertEqual(trial.receive(replace(ZERO, raw=1)), "closed")
        self.assertEqual(trial.value, 0)

    def test_terminal_faults(self):
        for status, raw, expected in (("range", 0, "range"), ("saturated", 0, "saturated"),
                                      ("ok", 3, "range"), ("ok", -3, "range")):
            trial = start()
            self.assertEqual(trial.receive(replace(ZERO, status=status, raw=raw)), expected)
            self.assertIsNone(trial.value)
            self.assertEqual(trial.receive(ZERO), "closed")
            self.assertIsNone(trial.value)

    def test_reuse_after_restart(self):
        first = start()
        first.receive(replace(ZERO, raw=1))
        current = start(replace(KEY, generation=2))
        self.assertIsNone(current.value)
        self.assertEqual(current.receive(first.result), "mismatch")
        self.assertEqual(current.receive(replace(ZERO, key=current.key, raw=-2)), "ok")
        self.assertEqual(current.value, F(-1, 2))
        self.assertEqual(first.value, F(1, 4))

    def test_analog_examples(self):
        def read(channel, raw):
            key = replace(KEY, channel=channel, unit="1", offset=F(1, 2))
            trial = start(key)
            trial.receive(Reply(key, 110, "ok", raw))
            return trial.value

        for a, b, expected in ((1, -1, 1), (-1, 1, -1), (-1, -1, 0)):
            self.assertEqual(2 * (read("a", a) - read("b", b)), expected)

    def test_malformed(self):
        for reply in (replace(ZERO, raw=None), replace(ZERO, raw=False),
                      replace(ZERO, status="?"), replace(ZERO, acquired=100.5),
                      replace(ZERO, origin="")):
            trial = start()
            self.assertEqual(trial.receive(reply), "invalid")
            self.assertIsNone(trial.value)

    def test_acceptance_table(self):
        # 7 項目の一致／不一致 × 時刻 4 × 状態 5 × 生コード 6
        samples = {"generation": 0, "trial": 1, "channel": "I", "unit": "A",
                   "scale": F(1, 2), "offset": F(1), "clock": "other"}
        cases = accepted = 0
        for mask in product((0, 1), repeat=7):
            key = replace(KEY, **{k: samples[k] for k, bad in zip(samples, mask) if bad})
            for t, state, raw in product((99, 100, 110, 111),
                                         ("ok", "missing", "range", "saturated", "?"),
                                         (-3, -2, 0, 2, 3, None)):
                trial = start()
                answer = trial.receive(Reply(key, t, state, raw))
                valid = not any(mask) and t in (100, 110) and state == "ok" and raw in (-2, 0, 2)
                self.assertEqual(answer == "ok", valid, (mask, t, state, raw))
                self.assertEqual(trial.value is not None, valid)
                if any(mask) or t in (99, 111):
                    self.assertIsNone(trial.result)
                cases += 1
                accepted += valid
        self.assertEqual((cases, accepted), (15360, 6))


if __name__ == "__main__":
    unittest.main()
