"""表示 8 桁（数字の管 8 本、接頭辞 µ・m・なし・K・M）で、管に収まる範囲と、収まらないものを数える。

標準ライブラリだけ。机上の計算で、部品の採用や実測は含まない。
中の桁数は 16・24・32 版で 8・12・16 桁の仮枠、指数は −13〜＋13（二者 DR、2027-01-01）。
"""
from fractions import Fraction as Fr

D = 8                                   # 数字の管の本数
PREF = {"µ": -6, "m": -3, "": 0, "K": 3, "M": 6}
P = {16: 8, 24: 12, 32: 16}             # 中の十進の桁数（仮枠）
TOP_E, BOT_E = 13, -13

top_disp = (10**D - 1) * Fr(10) ** PREF["M"]
bot_disp = Fr(1, 10 ** (D - 1)) * Fr(10) ** PREF["µ"]
print("管に出せる端")
print(f"  上の端 {10**D - 1:,} M = {float(top_disp):.7e}   下の端 0.{'0' * (D - 2)}1 µ = {float(bot_disp):.0e}")
for W, p in P.items():
    top_in = (10**p - 1) * Fr(10) ** (TOP_E - p + 1)
    print(f"  {W} 版（中 {p} 桁）: 中の上の端 {float(top_in):.15e}、管の上の端との差 {float(top_in - top_disp):.3e}")

print("\n小さい値に残る桁（接頭辞 µ まで／n を足す）")
for e in (-13, -12, -9, -6):
    out = []
    for low in (-6, -9):
        k = e - low
        out.append(D if k >= 0 else max(0, D + k))
    print(f"  10^{e}: {out[0]} 桁／{out[1]} 桁")

print("\n8 桁を超える整数")
for W, p in P.items():
    int_digits = min(p, TOP_E + 1)      # 上の端 9.99…×10^13 までに入る整数の桁数
    hidden = max(0, int_digits - D)
    note = "管にそのまま出る" if hidden == 0 else f"表示で丸める桁 最大 {hidden} 桁"
    over = f"、{p} 桁のうち {p - int_digits} 桁ぶんは上の端を超える" if p > int_digits else ""
    print(f"  {W} 版: 整数で持てるのは {int_digits} 桁まで、{note}{over}")

print("\n上の端のすぐ下で、8 桁に丸めると 9 桁になる値")
edge = (Fr(10**D) - Fr(1, 2)) * Fr(10) ** PREF["M"]      # 99,999,999.5 M
print(f"  境は {float(edge):.8e}（99,999,999.5 M）以上")
for W, p in P.items():
    top_in = (10**p - 1) * Fr(10) ** (TOP_E - p + 1)
    step = Fr(10) ** (TOP_E - p + 1)
    n = 0 if top_in < edge else int((top_in - edge) / step) + 1
    print(f"  {W} 版: この幅にある中の値は {n:,} 個")

print("\n命令語 1 語と、変換の生の値を十進で示す桁数")
for W in (16, 24, 32):
    mx = 2**W - 1
    d = len(str(mx))
    print(f"  {W} bit: 最大 {mx:,}（十進 {d} 桁、16 進 {W // 4} 桁）→ 8 桁の管に{'入る' if d <= D else '入らない'}")

print("\n8 桁いっぱいの数を 1 語で数える")
for name, mx in (("表示 8 桁いっぱい", 10**D - 1), ("ストップウォッチを 99:59:59.99 まで", 100 * 3600 * 100 - 1),
                 ("ストップウォッチ 9:59:59.99 まで（決定の形）", 10 * 3600 * 100 - 1), ("1 日を 1/100 秒で", 24 * 3600 * 100 - 1)):
    row = "  ".join(f"{W}: {'○' if mx < 2**W else '×'}" for W in (16, 24, 32))
    print(f"  {name:<30} 最大 {mx:>11,}  {mx.bit_length()} bit   {row}")
print(f"  十進 8 桁を BCD のまま 1 語に: {4 * D} bit")
