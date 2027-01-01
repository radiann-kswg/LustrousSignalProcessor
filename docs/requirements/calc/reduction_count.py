"""十進の専用部の約分 1 回の重さを数える（机上。問い 20 の Claude 側の見積もり）。

前提（伝言板でそろえた条件）:
- BCD を 1 桁ずつ処理する。数は SRAM に 1 番地 1 桁で置く。符号は別に持つ。
- 約分は、正の分子と分母が SRAM にある所から、ユークリッドの互除法で
  最大公約数を出し、分子と分母をそれで割って、結果を SRAM に置くまで。
- 割り算は十進の筆算。商の 1 桁ごとに、引き算をくり返す。

数えるもの（作り方によらない数）:
- dig:   1 桁の加算・減算・比較の回数
- rd/wr: SRAM の読み出しと書き込みの回数
- ops:   複数桁の演算（比較・減算・加算・写し・桁数の走査）の回数
- pos:   商の桁の数

この道具の作りの仮定（Claude の案。Codex の案とは別に決めた）:
- 数の桁数を別に持ち、複数桁の演算は、要る桁数だけ回す。
- 割る数の桁ぞろえは番地の足し算で行い、SRAM の中身はずらさない。
- 余りは、割られる数の場所にそのまま残す。互除法の入れ替えは場所の名前の
  入れ替えで済ませ、写さない。
- 割り戻しのために、始めに分子と分母を 1 回ずつ写す。

クロックへの換算の仮定: SRAM の読み書き 1 回が 1 クロック、複数桁の演算 1 回の
準備に 2 クロック、商の 1 桁の準備に 2 クロック。1 桁の演算は、2 つ目の読み出しか
書き込みと同じクロックの中で済む。
"""
from dataclasses import dataclass

@dataclass
class Cost:
    dig: int = 0
    rd: int = 0
    wr: int = 0
    ops: int = 0
    pos: int = 0
    def __add__(self, o):
        return Cost(self.dig+o.dig, self.rd+o.rd, self.wr+o.wr, self.ops+o.ops, self.pos+o.pos)
    def clocks(self):
        return self.rd + self.wr + 2*self.ops + 2*self.pos

def nd(x):
    return len(str(x)) if x > 0 else 0

def copy(x):
    n = nd(x)
    return Cost(0, n, n, 1, 0)

def divide(n, d, keep_q, method):
    """n ÷ d。商と余りと重さを返す。method は 'compare'（比べてから引く）か
    'restore'（引いて、借りが出たら足し戻す）。"""
    assert d > 0
    c = Cost()
    ln, ld = nd(n), nd(d)
    q = 0
    r = n
    if ln >= ld:
        w = ld + 1                      # 1 回の引き算で回す桁数
        for k in range(ln - ld, -1, -1):
            qk = (r // (d * 10**k))
            assert 0 <= qk <= 9
            r -= qk * d * 10**k
            q += qk * 10**k
            c.pos += 1
            if method == 'compare':
                c.dig += (qk + 1) * w + qk * w          # 比較 qk+1 回、減算 qk 回
                c.rd  += (qk + 1) * 2*w + qk * 2*w
                c.wr  += qk * w
                c.ops += 2*qk + 1
            else:
                c.dig += (qk + 1) * w + w               # 減算 qk+1 回、足し戻し 1 回
                c.rd  += (qk + 2) * 2*w
                c.wr  += (qk + 2) * w
                c.ops += qk + 2
            if keep_q:
                c.wr += 1
    # 余りの桁数の走査（上の桁から、0 でない桁まで読む）
    c.rd += max(1, ld - nd(r) + 1); c.ops += 1
    return q, r, c

def reduce(num, den, method):
    assert num > 0 and den > 0
    c = copy(num) + copy(den)
    a, b = num, den
    steps = 0
    while b:
        _, r, cc = divide(a, b, False, method)
        c = c + cc
        a, b = b, r
        steps += 1
    g = a
    qn, rn, c1 = divide(num, g, True, method)
    qd, rd_, c2 = divide(den, g, True, method)
    assert rn == 0 and rd_ == 0
    return qn, qd, g, steps, c + c1 + c2

def fib_pair(digits):
    a, b = 1, 1
    while nd(a + b) <= digits:
        a, b = b, a + b
    return b, a          # 大きいほうを分子に

if __name__ == '__main__':
    import math
    F = 100_000  # Hz（仮）
    print('method   P  case             steps   dig      rd      wr     ops   pos   clocks   ms@100kHz')
    for method in ('compare', 'restore'):
        for P in (8, 12, 16):
            cases = [('84/126', 84, 126),
                     (f'fib<=P({P})', *fib_pair(P)),
                     (f'fib<=2P({2*P})', *fib_pair(2*P)),
                     ('(10^P-1)/1', 10**P - 1, 1)]
            for name, n, d in cases:
                qn, qd, g, steps, c = reduce(n, d, method)
                assert qn * g == n and qd * g == d and math.gcd(n, d) == g
                print(f'{method:8s} {P:2d}  {name:15s} {steps:5d} {c.dig:7d} {c.rd:7d} {c.wr:7d} {c.ops:6d} {c.pos:5d} {c.clocks():8d} {c.clocks()/F*1000:9.1f}')
    # 連続するフィボナッチ数より重い入力が無いかの小さな探索（P=3、全数）
    worst = max(((reduce(n, d, 'compare')[4].clocks(), n, d) for n in range(1, 1000) for d in range(1, 1000)))
    fb = reduce(*fib_pair(3), 'compare')[4].clocks()
    print('P=3 全数の最大:', worst, ' フィボナッチの組:', fib_pair(3), fb)
