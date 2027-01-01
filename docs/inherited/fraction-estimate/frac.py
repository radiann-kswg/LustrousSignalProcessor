"""7400sCCP16 既約分数の形（16-D47）の机上の見積もり。実行: py -3.14 frac.py

数えるのは、1 つの数の語数と、約分の回り数の上限と、分数のまま保てなくなる所だけ。
位相は「回り数 × 置いた値」の掛け算で、機械語では確かめていない。
"""
from fractions import Fraction
import random

# DIV（32÷16）と MUL は ISA16.md 8 章の値。ほかは置いた値（DIV のルーチンが 1 回り約 38 位相であることから）
PH = {'DIV': 615, 'MUL': 69, 'it1': 40, 'it2': 75, 'DIV22': 32 * 75, 'DIV42': 54 * 140, 'MUL22': 4 * 69 + 64}


def bgcd(a, b):
    """引き算と右シフトだけで最大公約数を求める。返すのは (最大公約数, 回り数)。"""
    if a == 0 or b == 0:
        return a | b, 0
    n = s = 0
    while not (a | b) & 1:
        a, b, s, n = a >> 1, b >> 1, s + 1, n + 1
    while a != b:
        if not a & 1:
            a >>= 1
        elif not b & 1:
            b >>= 1
        elif a > b:
            a = (a - b) >> 1
        else:
            b = (b - a) >> 1
        n += 1
    return a << s, n


def add(a, b, c, d):
    """a/b + c/d（どちらも既約、b と d は正）。先に分母どうしを約す。返すのは (分子, 分母, 回り数)。"""
    g, n1 = bgcd(b, d)
    t = a * (d // g) + c * (b // g)
    g2, n2 = bgcd(abs(t) % g, g)
    return t // g2, (b // g) * (d // g2), n1 + n2


def mul(a, b, c, d):
    """a/b × c/d。たすきに約してから掛ける。"""
    g1, n1 = bgcd(abs(a), d)
    g2, n2 = bgcd(abs(c), b)
    return (a // g1) * (c // g2), (b // g2) * (d // g1), n1 + n2


def reduced(limit):
    return [(n, d) for d in range(1, limit + 1) for n in range(1, limit + 1) if bgcd(n, d)[0] == 1]


def check_small(limit=24):
    fs = reduced(limit)
    worst = 0
    for a, b in fs:
        for c, d in fs:
            n, m, k = add(a, b, c, d)
            assert Fraction(n, m) == Fraction(a, b) + Fraction(c, d) and bgcd(abs(n), m)[0] == 1
            n, m, _ = add(a, b, -c, d)
            assert (n == 0 and Fraction(a, b) == Fraction(c, d)) or Fraction(n, m) == Fraction(a, b) - Fraction(c, d)
            n, m, k2 = mul(a, b, c, d)
            assert Fraction(n, m) == Fraction(a, b) * Fraction(c, d) and bgcd(n, m)[0] == 1
            worst = max(worst, k, k2)
    return len(fs), worst


def check_random(limit, count, seed):
    r = random.Random(seed)
    bits = limit.bit_length()
    worst = 0
    for _ in range(count):
        a, b, c, d = (r.randint(1, limit) for _ in range(4))
        g, _ = bgcd(a, b)
        a, b = a // g, b // g
        g, _ = bgcd(c, d)
        c, d = c // g, d // g
        n, m, k = add(a, b, c, d)
        assert Fraction(n, m) == Fraction(a, b) + Fraction(c, d)
        n, m, k2 = mul(a, b, c, d)
        assert Fraction(n, m) == Fraction(a, b) * Fraction(c, d)
        assert max(k, k2) <= 2 * (2 * bits - 2)
        worst = max(worst, k, k2)
    return worst


def fits(n, d, form):
    if form == 'each8':
        return abs(n) <= 99_999_999 and d <= 99_999_999
    if form == 'each4':
        return abs(n) <= 9_999 and d <= 9_999
    return len(str(abs(n))) + len(str(d)) <= 8  # 合わせて 8 桁（切れ目を動かす形）


def first_overflow(step, start, form):
    x, k = start, 1
    while True:
        k += 1
        x = step(x, k)
        if not fits(x.numerator, x.denominator, form):
            return k, x


if __name__ == '__main__':
    count, worst = check_small()
    print('small: fractions', count, 'pairs', count * count, 'max rounds', worst, 'OK')
    for limit, cnt in ((9_999, 20000), (99_999_999, 20000)):
        bits = limit.bit_length()
        print('random: limit', limit, 'bits', bits, 'bound per gcd', 2 * bits - 2, 'max rounds seen (2 gcds)', check_random(limit, cnt, 16))
    n, m, _ = mul(*add(0, 1, 1, 3)[:2], 3, 1)
    assert (n, m) == (1, 1)
    print('1/3 x 3 =', n, '/', m)
    for form in ('each8', 'each4', 'sum8'):
        k1, x1 = first_overflow(lambda x, k: x + Fraction(1, k), Fraction(1), form)
        k2, x2 = first_overflow(lambda x, k: x * Fraction(2, 3), Fraction(2, 3), form)
        print(form, '| 1+1/2+..+1/k leaves at k =', k1, x1, '| (2/3)^k leaves at k =', k2, x2)
    b1, b2 = 2 * 14 - 2, 2 * 27 - 2
    P = PH
    print('phases (desk) each4: add', 2 * b1 * P['it1'] + 5 * P['DIV'] + 3 * P['MUL'],
          'mul', 2 * b1 * P['it1'] + 4 * P['DIV'] + 2 * P['MUL'])
    print('phases (desk) each8: add', 2 * b2 * P['it2'] + 3 * P['DIV22'] + 2 * P['DIV42'] + 3 * P['MUL22'],
          'mul', 2 * b2 * P['it2'] + 4 * P['DIV22'] + 2 * P['MUL22'])
