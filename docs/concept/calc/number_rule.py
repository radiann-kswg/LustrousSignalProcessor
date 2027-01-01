"""数の種類と表示の規則の案を、手で書いた例で確かめる（机上。要件ではない）。

規則の案: 数は「正確」か「丸めた」のどちらかを持つ（「アナログ由来」は桁数の決め方が別なので、ここでは扱わない）。
正確な数は既約分数で、分子と分母はそれぞれ 8 桁まで。どちらかが 8 桁を超えたら、有効 8 桁へ丸めて「丸めた」に移り、戻らない。
整数値の形で示すのは、正確で分母が 1 の数だけ。ほかは実数値の形（接頭辞を優先）で示す。
表示の形は、旧 7400sCCP16 の写しの rule.py をそのまま使う。
使い方: python number_rule.py
"""
import sys
from decimal import ROUND_HALF_UP, Context, Decimal
from fractions import Fraction as F
from pathlib import Path

OLD = Path(__file__).resolve().parents[2] / 'inherited/7400sCCP16/work-in-progress/2027-01-01_ccp16_display_rule'
sys.dont_write_bytecode = True
sys.path.insert(0, str(OLD))
import rule  # noqa: E402

LIMIT = 10 ** 8


def round8(v):
    """分数を有効 8 桁へ四捨五入する。商を 60 桁で切り捨ててから丸めるので、二重の丸めは起きない。"""
    cut = Context(prec=60, rounding='ROUND_DOWN').divide(Decimal(v.numerator), Decimal(v.denominator))
    return F(Context(prec=8, rounding=ROUND_HALF_UP).plus(cut))


def settle(v, exact):
    if exact and abs(v.numerator) < LIMIT and v.denominator < LIMIT:
        return v, True
    return round8(v), False


def calc(a, op, b):
    (x, ex), (y, ey) = a, b
    v = x + y if op == '+' else x - y if op == '-' else x * y if op == '*' else x / y
    return settle(v, ex and ey)


def show(n):
    v, exact = n
    d = Context(prec=60).divide(Decimal(v.numerator), Decimal(v.denominator))
    return rule.show_d(d, exact and v.denominator == 1)


def run(start, *steps):
    n = settle(F(start), True)
    for op, b in steps:
        n = calc(n, op, settle(F(b), True))
    return n


K, M, U = ' K', ' ' + rule.PRE[6], ' ' + rule.PRE[-6]
# (名前, 答え, 正確か, 出る形)。形は規則の文から手で書いた
CASES = [
    ('1500', run(1500), True, '____1500'),
    ('1 ÷ 3', run(1, ('/', 3)), True, '333.33333 m'),
    ('1 ÷ 3 × 3', run(1, ('/', 3), ('*', 3)), True, '_______1'),
    ('1500 ＋ 0.5', run(1500, ('+', '0.5')), True, '1.5005000' + K),
    ('1500 ＋ 0.5 ＋ 0.5', run(1500, ('+', '0.5'), ('+', '0.5')), True, '____1501'),
    ('7 ÷ 2 × 2', run(7, ('/', 2), ('*', 2)), True, '_______7'),
    ('99,999,999 ＋ 1', run(99999999, ('+', 1)), False, '100.00000' + M),
    ('99,999,999 ＋ 1 － 1', run(99999999, ('+', 1), ('-', 1)), False, '99.999999' + M),
    ('41,152,263 × 3', run(41152263, ('*', 3)), False, '123.45679' + M),
    ('1 ÷ 99,999,999', run(1, ('/', 99999999)), True, '0.0100000' + U + '（有効 6 桁）'),
    ('1/9,999 ＋ 1/10,001', calc(run(1, ('/', 9999)), '+', run(1, ('/', 10001))), True, '200.00000' + U),
    ('1/99,999 ＋ 1/99,998', calc(run(1, ('/', 99999)), '+', run(1, ('/', 99998))), False, '20.000300' + U),
]

if __name__ == '__main__':
    print('| 操作 | 種類 | 表示 |\n|---|---|---|')
    for name, n, exact, want in CASES:
        assert (n[1], show(n)) == (exact, want), (name, n, show(n), want)
        print(f"| {name} | {'正確' if exact else '丸めた'} | {show(n)} |")
    h = [run(0)]
    while h[-1][1]:
        h.append(calc(h[-1], '+', run(1, ('/', len(h)))))
    assert len(h) - 2 == 18               # 構想書 4.2 節: 1 + 1/2 + … は 1/18 まで正確
    print(f'手で書いた例 {len(CASES)} 件と一致。1 ＋ 1/2 ＋ … は 1/{len(h) - 2} まで正確。')
