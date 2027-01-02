"""1 桁の BCD 加減算と、不正な桁で止める境の、別の道具での照合（Claude）。

- digit(): 74HC の配線論理（283×2、86×2、08×2、32×1、4002×1 = 8 個）の、ゲートの単位の模型。
  Codex の decimal_digit.py を読む前に書いた。
- 1) 1,024 通りで、この模型、Codex の digit()、Codex の表 table_word() を、整数の計算と比べる。
- 2) 多桁の連鎖（8〜34 桁、乱数）で、繰上りと借りを比べる。
- 3) 境の 208 通り（13 状態 × 再初期化・時間切れ・保持・入力の有効）を、
     文書の優先の順（再初期化 > 異常 > 保持 > 通常）から別に書いた期待値と比べる。
- 4) 約分の模型に故障を入れる。桁回路の入力が A〜F になった場合と、
     桁回路の出力（結果の桁）だけが A〜F になった場合を分けて数える。
机上の模型の照合で、回路図も実測も無い。
使い方: python3 digit_check.py（リポジトリの docs/requirements/calc で実行）
"""
import itertools
import math
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'concept', 'calc'))
import decimal_digit as cx          # noqa: E402  Codex の桁回路
import decimal_states as st         # noqa: E402  Codex の約分の状態の模型


def add4(a, b, c):                  # 74HC283
    s = a + b + c
    return s & 15, s >> 4


def digit(a, b, cin, sub):
    bx = b ^ (15 if sub else 0)                 # 74HC86 ×4
    c0 = cin ^ sub                              # 74HC86 ×1（減算は借りを反転して入れる）
    s, c4 = add4(a, bx, c0)                     # 74HC283（1 個目）
    over = (s >> 3 & 1) & ((s >> 2 & 1) | (s >> 1 & 1))     # 74HC32 ×1、74HC08 ×1
    nsub = sub ^ 1                              # 74HC86 ×1（反転）
    corr = (c4 ^ sub) | (nsub & over)           # 74HC86 ×1、74HC08 ×1、74HC32 ×1
    k = (corr << 1) | ((nsub & corr) << 2) | ((sub & corr) << 3)   # 74HC08 ×2。加算は +6、減算は +10
    r, _ = add4(s, k, 0)                        # 74HC283（2 個目）。この繰上りは次の桁へ渡さない
    zero = int(r == 0)                          # 74HC4002 の半分
    va = (a >> 3 & 1) & ((a >> 2 & 1) | (a >> 1 & 1))       # 74HC32 ×1、74HC08 ×1
    vb = (b >> 3 & 1) & ((b >> 2 & 1) | (b >> 1 & 1))       # 74HC32 ×1、74HC08 ×1
    valid = 1 - (va | vb)                       # 74HC4002 の残り半分
    return r, corr, zero, valid


def ref(a, b, cin, sub):
    if a > 9 or b > 9:
        return None
    t = a - b - cin if sub else a + b + cin
    return t % 10, int(t < 0 or t > 9), int(t % 10 == 0), 1


def part1():
    bad = tab = inv = 0
    nand = set()
    for a, b in itertools.product(range(16), repeat=2):
        for c, s in itertools.product(range(2), repeat=2):
            e = ref(a, b, c, s)
            m = digit(a, b, c, s)
            d, f, z, v, g = cx.digit(a, b, c, s)
            nand.add(g)
            if e is None:
                inv += 1
                bad += (m[3] != 0) + (v != 0)
            else:
                bad += (m != e) + ((d, f, z, v) != e)
            w = cx.table_word((s << 9) | (c << 8) | (b << 4) | a)
            tab += w != (0 if e is None else 64 + 32 * e[2] + 16 * e[1] + e[0])
    print(f'1) 入力 1,024 通り（有効 {1024 - inv}、無効 {inv}）: 2 つの模型の違い {bad}、表の違い {tab}、Codex の NAND {sorted(nand)}')
    print('   Claude の形: XOR 7、AND 6、OR 4、4 入力 NOR 2、4 bit 加算 2 = 283×2、86×2、08×2、32×1、4002×1 = 8 個')


def part2():
    rnd = random.Random(1)
    bad = n = 0
    for p in (8, 12, 16, 18, 26, 34):
        for _ in range(2000):
            x, y, s = rnd.randrange(10**p), rnd.randrange(10**p), rnd.randrange(2)
            for fn in (digit, cx.digit):
                c = out = 0
                for i in range(p):
                    r = fn(x // 10**i % 10, y // 10**i % 10, c, s)
                    out += r[0] * 10**i
                    c = r[1]
                e = x - y if s else x + y
                bad += out != e % 10**p or c != int(e < 0 or e >= 10**p)
                n += 1
    print(f'2) 多桁の連鎖 {n:,} 回（8〜34 桁）: 違い {bad}')


def part3():
    names = 'COPY_R COPY_W PAD DIV POS A B CMP SUB PUT Q TOP ZERO'.split()
    rd, wr = {'COPY_R', 'A', 'B', 'TOP'}, {'COPY_W', 'PAD', 'PUT', 'Q'}
    ck = {'COPY_W', 'CMP', 'SUB', 'PUT', 'Q', 'ZERO'}
    bad = n = 0
    for name in names:
        for reset, timeout, hold, valid in itertools.product((False, True), repeat=4):
            if reset:
                e = ('IDLE', 1, 1)
            elif timeout or (name in ck and not valid):
                e = ('FAULT', 1, 1)
            elif hold:
                e = (name, 1, 1)
            else:
                e = ('STEP', int(name not in rd), int(name not in wr))
            g = st.control(name, reset=reset, timeout=timeout, hold=hold, digit_valid=valid)
            bad += g != e
            bad += g[1] == 0 and g[2] == 0                  # 読みと書きが同時に下がらない
            n += 1
    print(f'3) 境の {n} 通り: 違い {bad}')


def part4():
    orig_digit, orig_checked = st.bcd_digit, st.checked_digit
    rnd = random.Random(11)

    def run_with(patch_digit, patch_checked, a, b):
        st.bcd_digit, st.checked_digit = patch_digit, patch_checked
        try:
            r = st.run(a, b, 8)
            g = math.gcd(a, b)
            return '正しい結果' if r[:2] == (a // g, b // g) else '誤った結果'
        except ValueError:
            return '止まった'
        except AssertionError:
            return '模型の中の assert'
        finally:
            st.bcd_digit, st.checked_digit = orig_digit, orig_checked

    # 4a) 入力（保持した桁）が A〜F
    tally = Counter()
    for _ in range(3000):
        a, b = rnd.randrange(1, 10**8), rnd.randrange(1, 10**8)
        k = [0]

        def count(x, y, c, s):
            k[0] += 1
            return orig_digit(x, y, c, s)
        run_with(count, orig_checked, a, b)
        at, val, side = rnd.randrange(1, k[0] + 1), rnd.randrange(10, 16), rnd.randrange(2)
        k = [0]

        def inj(x, y, c, s):
            k[0] += 1
            if k[0] == at:
                x, y = (val, y) if side == 0 else (x, val)
            return orig_digit(x, y, c, s)
        tally[run_with(inj, orig_checked, a, b)] += 1
    print('4a) 桁回路の入力を 1 回だけ A〜F に変える（3,000 回）:', dict(tally))

    # 4b) 出力（結果の桁）だけが A〜F。有効の印は入力から作るので 1 のまま
    tally = Counter()
    for _ in range(4000):
        a, b = rnd.randrange(1, 10**8), rnd.randrange(1, 10**8)
        k = [0]

        def count(state, x, y=0, c=0):
            k[0] += 1
            return orig_checked(state, x, y, c)
        run_with(orig_digit, count, a, b)
        at, val = rnd.randrange(1, k[0] + 1), rnd.randrange(10, 16)
        k, hit = [0], [None]

        def inj(state, x, y=0, c=0):
            k[0] += 1
            d, f = orig_checked(state, x, y, c)
            if k[0] == at:
                hit[0] = state
                return val, f
            return d, f
        out = run_with(orig_digit, inj, a, b)
        tally[(hit[0], out)] += 1
    print('4b) 桁回路の出力の桁を 1 回だけ A〜F に変える（4,000 回）。行ごとの結果:')
    for key in sorted(tally):
        print(f'    {key[0]:7s} {key[1]}: {tally[key]}')


if __name__ == '__main__':
    part1()
    part2()
    part3()
    part4()
