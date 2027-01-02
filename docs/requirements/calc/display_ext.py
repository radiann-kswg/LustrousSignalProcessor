"""表示の拡張（二者 DR の問い 16・18）の机上の計算。

- 接頭辞に n を足したとき、小さい値に残る桁。
- 表示を 12 桁・16 桁に広げたとき（ND414Mk01、ND814Mk01 を足す組み合わせ）の、
  管の本数、駆動 IC の数、8 桁のときに収まらなかったものの行き先。
- 足した桁を、標準の組の上 4 桁と下 4 桁の間に入れたとき（所有者、2027-01-02）の、
  桁の割り振りと、時刻の区切りを出せる位置。

走らせ方: python3 display_ext.py （Windows は py -3.14 -X utf8 -B display_ext.py）
"""
PREFIX = {'n': -9, 'u': -6, 'm': -3, '': 0, 'K': 3, 'M': 6}


def sig_digits(exp10, digits, prefixes):
    """10**exp10 を、digits 本の数字の管と接頭辞で示すときに残る有効桁の最大。

    小数点の左は 1 本以上。値 v = 10**(exp10 - p) を接頭辞 p で示す。
    v >= 1 なら整数部の桁が digits 以下であること。v < 1 なら 0.00…d の形で、
    先頭の 0 と、小数点の後の 0 の分だけ桁が減る。
    """
    best = 0
    for p in prefixes:
        e = exp10 - PREFIX[p]
        if e >= 0:
            if e + 1 <= digits:
                best = max(best, digits)
        else:
            left = digits - (-e)          # 0.000d: 先頭の 0 が 1 本、後の 0 が -e-1 本
            best = max(best, left)
    return best


def main():
    base = ['u', 'm', '', 'K', 'M']
    with_n = base + ['n']
    print('1) 小さい値に残る桁（数字の管の本数ごと）')
    print('   管   接頭辞    10^-9  10^-12  10^-13')
    for d in (8, 12, 16):
        for name, ps in (('µ まで', base), ('n を足す', with_n)):
            row = [sig_digits(e, d, ps) for e in (-9, -12, -13)]
            print(f'   {d:2d}   {name:8s} {row[0]:5d} {row[1]:7d} {row[2]:7d}')

    print('2) 表示の組み合わせ（記号の管は、符号 1 本と右側 3 本で共通）')
    combos = [
        (8, 'ND814Mk02 + ND419Mk01', 3),
        (12, 'ND414Mk01 + ND814Mk02 + ND419Mk01', 1 + 3),
        (16, 'ND814Mk01 + ND814Mk02 + ND419Mk01', 2 + 3),
    ]
    for d, name, ics in combos:
        print(f'   数字 {d:2d} 本  管の合計 {d + 4:2d} 本  74141 系 {ics} 個  {name}')

    print('3) 中の桁数 P と表示の桁数 D')
    for model, p in ((16, 8), (24, 12), (32, 16)):
        int_digits = min(p, 14)            # 整数として持てる桁（範囲の内）
        for d in (8, 12, 16):
            if d < 8 or (d > 8 and d > p):
                continue
            hidden = max(0, int_digits - d)
            # 上の端の直下: P 桁の値を D 桁に丸めて桁上がりする個数（接頭辞 M、整数部 8 桁）
            if p > d:
                carry = 5 * 10 ** (p - d - 1)
            else:
                carry = 0
            print(f'   {model} 版 P={p:2d} D={d:2d}: 整数 {int_digits} 桁まで、'
                  f'表示で隠れる桁 最大 {hidden}、上の端で桁上がりする値 {carry} 個')

    print('4) 語を十進で示すときの桁')
    for bits in (16, 24, 32):
        n = len(str(2 ** bits - 1))
        print(f'   {bits} bit = {2 ** bits - 1} は {n} 桁: '
              + ' '.join(f'D={d}:{"入る" if n <= d else "入らない"}' for d in (8, 12, 16)))

    print('5) 表示いっぱいの数を 2 進で数えるのに要る幅')
    for d in (8, 12, 16):
        v = 10 ** d - 1
        print(f'   {d} 桁 {v} は {v.bit_length()} bit')

    print('6) 足した桁を上 4 桁と下 4 桁の間に入れたときの割り振り（桁は左から 1〜N）')
    for d in (8, 12, 16):
        parts = [f'上 4 桁 = 1〜4']
        if d > 8:
            parts.append(f'足した {d - 8} 桁 = 5〜{d - 4}')
        parts.append(f'下 4 桁 = {d - 3}〜{d}')
        print(f'   N={d:2d}: ' + '、'.join(parts))

    print('7) 時刻の区切り（左の管の右の点と、右隣の管の左の点）を出せる位置')
    print('   区切りは、左の管に右の点が要る。右の点を持つ基板の案ごとに比べる')
    fmts = (('時計 hh:mm:ss', 6, (2, 4)), ('経過時間 hh:mm:ss.cc', 8, (2, 4)))
    for d in (8, 12, 16):
        upper = set(range(1, 5))
        lower = set(range(d - 3, d + 1))
        cases = (('下 4 桁だけ', lower), ('上 4 桁と下 4 桁', upper | lower),
                 ('数字の基板ぜんぶ', set(range(1, d + 1))))
        for cname, dots in cases:
            ok = [k for k in range(1, d) if k in dots]
            print(f'   N={d:2d} 右の点 = {cname}: 区切りを置ける桁の後ろ = {ok}')
            for name, width, colons in fmts:
                res = []
                for side, first in (('左詰め', 1), ('右詰め', d - width + 1)):
                    need = [first - 1 + c for c in colons]
                    res.append(f'{side}（{need[0]}・{need[1]} 桁目の後ろ）'
                               f'{"出せる" if all(k in dots for k in need) else "出せない"}')
                print(f'        {name}: ' + '、'.join(dict.fromkeys(res)))


if __name__ == '__main__':
    main()
