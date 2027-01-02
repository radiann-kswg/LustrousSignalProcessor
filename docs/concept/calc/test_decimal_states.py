"""状態ごとの動作を既約分数と既存の手数で照合する。"""
import unittest
from fractions import Fraction
from itertools import product
from unittest.mock import patch

import decimal_states
from decimal_states import run, control, READ, WRITE
from reduction import fibonacci_pair, reduce_pair


class StateTest(unittest.TestCase):
    def test_corrupt_subtraction_result(self):
        # 1−1 の入力自体は有効。SUB で作った桁だけを 0xA に壊す。
        circuit = decimal_states.bcd_digit

        def corrupt(a, b, c, sub):
            d, flag, zero, valid, count = circuit(a, b, c, sub)
            return (10 if a == b == 1 else d), flag, zero, valid, count

        with patch.object(decimal_states, "bcd_digit", corrupt):
            with self.assertRaisesRegex(ValueError, "PUT: 不正な BCD"):
                run(1, 1)

    def test_invalid_stored_digits(self):
        for state in ("COPY_W", "CMP", "SUB", "PUT", "Q", "ZERO"):
            for bad in range(10, 16):
                with self.assertRaisesRegex(ValueError, state):
                    decimal_states.checked_digit(state, bad)
                if state in ("CMP", "SUB"):
                    with self.assertRaisesRegex(ValueError, state):
                        decimal_states.checked_digit(state, 0, bad)
            for d in range(10):
                self.assertEqual(decimal_states.checked_digit(state, d), (d, 0))

    def test_guard(self):
        for state in decimal_states.ACTIVE:
            for reset, timeout, valid, hold in product((False, True), repeat=4):
                out = control(state, reset=reset, timeout=timeout, digit_valid=valid, hold=hold)
                self.assertNotEqual(out[1:], (0, 0))
                if reset:
                    self.assertEqual(out, ("IDLE", 1, 1))
                elif timeout or (not valid and state in {"COPY_W", "CMP", "SUB", "PUT", "Q", "ZERO"}):
                    self.assertEqual(out, ("FAULT", 1, 1))
                elif hold:
                    self.assertEqual(out, (state, 1, 1))
                else:
                    self.assertEqual(out, ("STEP", int(state not in READ), int(state not in WRITE)))

        fault, *pins = control("PUT", digit_valid=False, hold=True)
        self.assertEqual((fault, pins), ("FAULT", [1, 1]))
        self.assertEqual(control(fault, start=True), ("FAULT", 1, 1))
        idle, *_ = control(fault, reset=True, start=True)
        self.assertEqual(control(idle, start=True), ("COPY_R", 1, 1))
        self.assertEqual(control("PUT", hold=True), ("PUT", 1, 1))
        self.assertEqual(control("PUT"), ("STEP", 1, 0))

    def test_example(self):
        a, b, visits = run(84, 126)
        self.assertEqual((a, b, sum(visits.values())), (2, 3, 246))
        self.assertEqual((visits["CMP"], visits["SUB"]), (42, 24))
        n, d, counts = run(95149758, 51632449, 8)
        self.assertEqual((n, d, sum(counts.values())), (8649978, 4693859, 4253))

    def test_counts_and_limits(self):
        for p, sample in [(8, (92689770, 46942780)), (12, (123282932780, 669224421180)),
                          (16, (8670923733441753, 4632390354841662))]:
            m = 10**p - 1
            for pair in [fibonacci_pair(p), fibonacci_pair(2*p), (m, 1), sample,
                         (2*m*m, m*m), (2*m*m-1, m*m), (1, m*m),
                         (m*m+(m-1)**2, m*(m-1))]:
                n, d, counts = run(*pair, p)
                expected = Fraction(*pair)
                self.assertEqual((n, d), (expected.numerator, expected.denominator))
                cost = reduce_pair(*pair)[2]
                self.assertEqual([sum(counts[s] for s in group) for group in (READ, WRITE)],
                                 [cost.read, cost.write])
                self.assertEqual([counts[s] for s in ("DIV", "POS", "CMP", "SUB", "ZERO")],
                                 [cost.divisions, cost.positions, cost.compare, cost.subtract, cost.scan])
                self.assertEqual(sum(counts.values()), cost.cycles)
        for pair in [(0, 1), (1, 0), (10**17, 1), (1, 10**16)]:
            with self.assertRaises(ValueError):
                run(*pair, 8)

    def test_pairs(self):
        for a in range(1, 100):
            for b in range(1, 100):
                f = Fraction(a, b)
                self.assertEqual(run(a, b, 8)[:2], (f.numerator, f.denominator))

    def test_control(self):
        for state in ("COPY_R", "A", "B", "TOP"):
            self.assertEqual(control(state), ("STEP", 0, 1))
        for state in ("COPY_W", "PAD", "PUT", "Q"):
            self.assertEqual(control(state), ("STEP", 1, 0))
        for state in ("DIV", "POS", "CMP", "SUB", "ZERO"):
            self.assertEqual(control(state), ("STEP", 1, 1))
        for state in run(84, 126)[2]:
            self.assertEqual(control(state, hold=True), (state, 1, 1))
            self.assertEqual(control(state, start=True), control(state))
            self.assertEqual(control(state, reset=True, timeout=True), ("IDLE", 1, 1))
            self.assertEqual(control(state, timeout=True, hold=True), ("FAULT", 1, 1))
        self.assertEqual(control("FAULT", start=True), ("FAULT", 1, 1))
        self.assertEqual(control("IDLE", start=True), ("COPY_R", 1, 1))
        self.assertEqual(control("END", ack=True, start=True), ("IDLE", 1, 1))
        self.assertEqual(control("END", start=True), ("END", 1, 1))
        self.assertEqual(control("FAULT", reset=True, start=True), ("IDLE", 1, 1))
        self.assertEqual(control("IDLE", hold=True, start=True), ("IDLE", 1, 1))
