"""手計算と標準ライブラリで桁直列の見積もりを照合する。"""
import unittest
from fractions import Fraction

from reduction import Cost, divide, reduce_pair, fibonacci_pair


class ReductionTest(unittest.TestCase):
    def test_one(self):
        a, b, cost = reduce_pair(1, 1)
        self.assertEqual((a, b), (1, 1))
        # 入力を複写、上位の 0 を 4 か所へ書く。1÷1 が 3 回。
        self.assertEqual((cost.compare, cost.subtract, cost.read, cost.write),
                         (12, 6, 32, 14))
        self.assertEqual(cost.cycles, 73)

    def test_division(self):
        for a in range(1, 100):
            for b in range(1, 100):
                c = Cost()
                q, r = divide(a, b, c, True)
                self.assertEqual((q, r), divmod(a, b))
                self.assertEqual(c.subtract, (len(str(b)) + 1) * sum(map(int, str(q))))
                n, d, _ = reduce_pair(a, b)
                f = Fraction(a, b)
                self.assertEqual((n, d), (f.numerator, f.denominator))

    def test_limits(self):
        self.assertEqual(fibonacci_pair(3), (987, 610))
        for p in (8, 12, 16):
            m = 10**p - 1
            n, d, _ = reduce_pair(2*m*m, m*m)
            self.assertEqual((n, d), (2, 1))
            self.assertEqual(reduce_pair(m, 1)[:2], (m, 1))
        for pair in ((0, 1), (1, 0), (-1, 1), (False, 1)):
            with self.assertRaises(ValueError):
                reduce_pair(*pair)
            with self.assertRaises(ValueError):
                divide(*pair, Cost(), False)

    def test_step_count_does_not_bound_time(self):
        for p, pair in ((8, (92689770, 46942780)),
                        (12, (123282932780, 669224421180)),
                        (16, (8670923733441753, 4632390354841662))):
            reference = reduce_pair(*fibonacci_pair(p))[2]
            example = reduce_pair(*pair)[2]
            self.assertLess(example.divisions, reference.divisions)
            self.assertGreater(example.cycles, reference.cycles)


if __name__ == "__main__":
    unittest.main()
