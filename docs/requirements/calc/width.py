"""LustrousSignal16・24・32 の補足の計算（机上）。実行: py -3.14 width.py

前提は docs/REQUIREMENTS.md の LS-D02（W = 16・24・32）と、有効桁数の案 P = 8・12・16。
1 区切り 10 µs、十進 1 桁ずつの加減算は構想書 4.1 節と同じ置き方。実測でも機械語の数でもない。
"""
from math import ceil, log2, sqrt
from statistics import mean
import random

M = ((16, 8), (24, 12), (32, 16))
US = 10


def gcd_cost(a, b):
    """桁を送りながら引く手順で約分するときの加減算の回数。引きすぎの検出も 1 回と数える。"""
    c = 0
    while b:
        for i in range(max(0, len(str(a)) - len(str(b))), -1, -1):
            t = b * 10**i
            q = a // t
            a -= q * t
            c += q + 1
        a, b = b, a
    return c


print('W   P  実数 分数（語、十進。符号・印・別の 4 bit と指数 6 bit を加える）')
for w, p in M:
    print(w, p, ceil((4 * p + 10) / w), ceil((8 * p + 4) / w), ' 途中', 4 * (2 * p + 1), 'bit', ceil(4 * (2 * p + 1) / w), '語')

print('\n専用部の時間 ms（掛け算と割り算は上限、約分は 2 万組の平均と最長）')
r = random.Random(20270101)
for w, p in M:
    mul, div = 9 * p * (p + 1), 10 * (p + 1) * (p + 2)
    n = 2 * p + 1
    L = [gcd_cost(r.randint(10**(n - 1), 10**n - 1), r.randint(10**(n - 2), 10**(n - 1) - 1)) for _ in range(20000)]
    print(w, p, '掛け算', mul * US / 1000, '割り算', div * US / 1000, '約分', n, '桁 平均', round(mean(L) * (n + 1) * US / 1000, 1), '最長', round(max(L) * (n + 1) * US / 1000, 1))

print('\n幅に比例する IC（4 bit ずつ／8 bit ずつ）', [(w // 4, w // 8) for w, _ in M])

noise = sqrt(4 * 1.380649e-23 * 300.15 * 10e3 * 1e3)
print('\n10 kΩ・1 kHz・27 °C の熱雑音', round(noise * 1e6, 3), 'uV rms')
for b in (12, 13, 16, 24, 32):
    lsb = 20 / 2**b
    print(b, 'bit', f'{lsb * 1e6:.4g} uV', f'雑音 / 1 目盛り {noise / lsb:.3g}')
print('SINAD 86 dB ->', round((86 - 1.76) / 6.02, 1), 'bit / 直線からのずれ 15 ppm, 3 ppm ->', [round(-log2(x) / log2(10), 1) for x in (15e-6, 3e-6)], '桁')
