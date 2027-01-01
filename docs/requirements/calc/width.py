"""LustrousSignal16・24・32 の比べ（机上）。実行: py -3.14 width.py

数えるのは、語数、線の本数に比例する IC の個数、旧い見積もりと同じ置き方の位相、変換の目盛りと雑音。
実測でも機械語の数でもない。置いた値は旧 16 の fraction-estimate/frac.py と同じ。
"""
from math import ceil, log2, sqrt

W = (16, 24, 32)
words = lambda bits, w: ceil(bits / w)
BIN8 = (10**8 - 1).bit_length()                 # 27
PROD = ((10**8 - 1) ** 2).bit_length()          # 8 桁×8 桁
SUM = (2 * (10**8 - 1) ** 2).bit_length()       # 分数の足し算の途中（分子）
EXP, SIGN, MARK, FORM = 5, 1, 2, 1              # 指数 27 通り、符号、印 3 通り、実数か分数か
assert BIN8 == 27 and 2**EXP >= 27

rows = {
    '8 桁の整数だけ（二進）': BIN8,
    '8 桁の整数だけ（十進）': 32,
    '実数値（二進）': BIN8 + EXP + SIGN + MARK + FORM,
    '実数値（十進）': 32 + EXP + SIGN + MARK + FORM,
    '分数（二進）': 2 * BIN8 + SIGN + MARK + FORM,
    '分数（十進）': 64 + SIGN + MARK + FORM,
    '積の途中（二進）': PROD,
    '分数の足し算の途中（二進）': SUM,
    '分数の足し算の途中（十進 17 桁）': 68,
}
for k, b in rows.items():
    print(f'{k:18} {b:3} bit', [words(b, w) for w in W])

print('\n線に比例する IC の個数（4 bit ずつ／8 bit ずつ）', [(w // 4, w // 8) for w in W])

# 位相: 1 回りは 1 語 40、2 語 75（frac.py の置いた値）。n 語は 5 + 35n とみなす。
it = lambda n: 5 + 35 * n
assert it(1) == 40 and it(2) == 75
print('\n二進だけで計算した場合の位相（frac.py の置き方を語数で広げた）')
for w in W:
    n, n2 = words(BIN8, w), words(SUM, w)
    gcd = 2 * 52 * it(n)                        # 最大公約数 2 回、1 回の上限 52 回り
    div22 = 32 * it(n)                          # frac.py と同じ 32 回り
    div42 = 54 * it(n2)                         # 54 回り、途中は n2 語
    mulb = 27 * it(n2)                          # 1 bit ずつ足す掛け算（MUL 命令なし）
    add = gcd + 3 * div22 + 2 * div42 + 3 * mulb
    mul = gcd + 4 * div22 + 2 * mulb
    print(w, '語', n, n2, '掛け算', mulb, '割り算', div42, '分数の足し算', add, '分数の掛け算', mul,
          '-> ms @10us', [round(x / 100, 1) for x in (mulb, div42, add, mul)])

print('\n変換: ±10 V（幅 20 V）の 1 目盛り')
k, T, R, B = 1.380649e-23, 300.15, 10e3, 1e3
noise = sqrt(4 * k * T * R * B)
print('10 kΩ・1 kHz・27 °C の熱雑音 uV rms', round(noise * 1e6, 3))
for b in (12, 13, 16, 24, 32):
    lsb = 20 / 2**b
    print(b, 'bit', f'{lsb*1e6:.4g} uV', '雑音との比', f'{lsb/noise:.3g}')
for d in (2, 3, 4):
    print(d, '桁に要る目盛り', round(log2(2 * 10**d), 1), 'bit（±の分を含む）')
print('10 kΩ の雑音の 6.6 倍（ほぼ全部が入る幅）で見た上限', round(log2(20 / (6.6 * noise)), 1), 'bit')
