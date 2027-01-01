"""正の分数を約分する場合の、1 桁直列 BCD と単一ポート SRAM の机上例。"""
from dataclasses import dataclass
from random import Random


@dataclass
class Cost:
    divisions: int = 0
    positions: int = 0
    compare: int = 0
    subtract: int = 0
    scan: int = 0
    read: int = 0
    write: int = 0

    @property
    def cycles(self):
        return (self.read + self.write + self.compare + self.subtract
                + self.scan + self.divisions + self.positions)


def divide(a, b, cost, save):
    """正整数の筆算。上に 1 桁足して比較し、引ける間だけ引く。"""
    if type(a) is not int or type(b) is not int or a <= 0 or b <= 0:
        raise ValueError("筆算の対象は正整数どうし")
    cost.divisions += 1
    m, n = len(str(a)), len(str(b))
    q = 0
    for shift in range(m - n, -1, -1):
        cost.positions += 1
        step = b * 10**shift
        digit = 0
        while True:
            cost.read += 2*n + 1  # 除数の上の 0 は固定
            cost.compare += n + 1
            if a < step:
                break
            cost.read += 2*n + 1
            cost.subtract += n + 1
            cost.write += n + 1
            a -= step
            digit += 1
        q = 10*q + digit
        if save:
            cost.write += 1
    if m >= n:
        # 上から最初の非ゼロまで。余り 0 なら元の m 桁を全て見る。
        scanned = m - len(str(a)) + 1 if a else m
        cost.read += scanned
        cost.scan += scanned
    return q, a


def reduce_pair(a, b):
    if any(type(v) is not int or v <= 0 for v in (a, b)):
        raise ValueError("約分の時間を数える範囲は正整数どうし")
    size = len(str(a)) + len(str(b))
    cost = Cost(read=size, write=size+4)
    x, y = a, b
    while y:
        _, rem = divide(x, y, cost, False)
        x, y = y, rem
    num, r1 = divide(a, x, cost, True)
    den, r2 = divide(b, x, cost, True)
    assert r1 == r2 == 0
    return num, den, cost


def fibonacci_pair(digits):
    a, b = 1, 1
    while a + b < 10**digits:
        a, b = a + b, a
    return a, b


def cases(p):
    return {"84/126": (84, 126), "F(P)": fibonacci_pair(p),
            "F(2P)": fibonacci_pair(2*p), "9…9/1": (10**p-1, 1)}


def sample(p, count=2000):
    rng = Random(20270102 + p)
    def draw():
        return rng.randrange(10**(p-1), 10**p)
    pairs = ((draw(), draw()) for _ in range(count))
    return max(pairs, key=lambda pair: reduce_pair(*pair)[2].cycles)


if __name__ == "__main__":
    for p in (8, 12, 16):
        for label, (a, b) in {**cases(p), "sample": sample(p)}.items():
            num, den, c = reduce_pair(a, b)
            print(p, label, a, b, "->", num, den, c.divisions-2, c.positions,
                  c.compare, c.subtract, c.scan, c.read, c.write, c.cycles,
                  f"{c.cycles/100:.2f} ms")
