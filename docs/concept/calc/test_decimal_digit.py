"""1 桁の入出力と、下位からつないだときの検査。"""
import unittest
from decimal_digit import digit, table_word
from decimal_cost import estimate


class DecimalDigit(unittest.TestCase):
    def test_allocation(self):
        gates = digit(9, 9, 1, 0)[-1]
        self.assertEqual(gates, 36)
        self.assertEqual(estimate(96, digit_gates=gates), (91, 444, 4680, 20750))

    def test_all_addresses(self):
        for address in range(1024):
            a, b = address & 15, (address >> 4) & 15
            c, sub = (address >> 8) & 1, address >> 9
            d, flag, zero, valid, _ = digit(a, b, c, sub)
            word = table_word(address)
            self.assertEqual(valid, int(a < 10 and b < 10))
            if not valid:
                self.assertEqual(word, 0)
                continue
            value = a - b - c if sub else a + b + c
            self.assertIn(d, range(10))
            self.assertEqual(d + (-10 if sub else 10) * flag, value)
            self.assertEqual(zero, int(d == 0))
            self.assertEqual(word, d | (flag << 4) | (zero << 5) | 64)

    def test_chains(self):
        for n in (8, 12, 16, 18, 26, 34):
            for sub in (0, 1):
                flag = 1
                for _ in range(n):
                    d, flag, zero, valid, _ = digit(0 if sub else 9, 0, flag, sub)
                    self.assertEqual((d, flag, zero, valid), (9*sub, 1, 1-sub, 1))
