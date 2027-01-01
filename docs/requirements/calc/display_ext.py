"""表示の拡張（二者 DR の問い 16・18）の机上の計算。

- 接頭辞に n を足したとき、小さい値に残る桁。
- 表示を 12 桁・16 桁に広げたとき（ND414Mk01、ND814Mk01 を足す組み合わせ）の、
  管の本数、駆動 IC の数、8 桁のときに収まらなかったものの行き先。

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


if __name__ == '__main__':
    main()
