"""IN-19A・IN-19B で示せる単位どうしの計算で、答えが管に出せるかを数える。

単位は「V・A・秒・メートル」の指数 4 つで表す。掛け算は指数を足し、割り算は引く。
机上の計算で、回路や実測ではない。標準ライブラリだけで動く。
"""
from itertools import product

# (V, A, s, m) の指数
TUBE = {            # IN-19B の 8 種
    "V": (1, 0, 0, 0), "A": (0, 1, 0, 0), "Ω": (1, -1, 0, 0), "S": (-1, 1, 0, 0),
    "F": (-1, 1, 1, 0), "H": (1, -1, 1, 0), "Hz": (0, 0, -1, 0), "T": (1, 0, 1, -2),
}
INNER = {           # 管に無いが、計算の途中や答えに出る量
    "W": (1, 1, 0, 0), "s": (0, 0, 1, 0), "C": (0, 1, 1, 0), "Wb": (1, 0, 1, 0),
    "J": (1, 1, 1, 0), "m²": (0, 0, 0, 2), "比": (0, 0, 0, 0),
}
NAME = {v: k for k, v in {**INNER, **TUBE}.items()}


def mul(a, b): return tuple(x + y for x, y in zip(a, b))
def div(a, b): return tuple(x - y for x, y in zip(a, b))


def table(op, sym):
    shown = inner = other = 0
    rows = []
    for (na, a), (nb, b) in product(TUBE.items(), repeat=2):
        r = op(a, b)
        n = NAME.get(r)
        if n in TUBE: shown += 1
        elif n in INNER: inner += 1
        else: other += 1
        rows.append((na, nb, n or "名前なし"))
    print(f"\n{sym}: 管に出せる {shown}、管に無い名前のある量 {inner}、名前なし {other}（全 {len(rows)} 組）")
    print("    " + " ".join(f"{n:>5}" for n in TUBE))
    for na in TUBE:
        print(f"{na:>3} " + " ".join(f"{r:>5}" for a, b, r in rows if a == na))


table(mul, "掛け算")
table(div, "割り算")

# 指数の範囲: 答えが管か INNER に入る計算だけを通すとき
allv = list(TUBE.values()) + list(INNER.values())
print("\n指数の範囲（V, A, s, m）:", [(min(v[i] for v in allv), max(v[i] for v in allv)) for i in range(4)])

# 管に無い量を経由して、管に出せる答えに戻る例
ex = [("Ω × F = s", mul(TUBE["Ω"], TUBE["F"])), ("1 ÷ (Ω × F) = Hz", div((0, 0, 0, 0), mul(TUBE["Ω"], TUBE["F"]))),
      ("H ÷ Ω = s", div(TUBE["H"], TUBE["Ω"])), ("V × A = W", mul(TUBE["V"], TUBE["A"])),
      ("W ÷ A = V", div(INNER["W"], TUBE["A"])), ("W ÷ (A × A) = Ω", div(INNER["W"], mul(TUBE["A"], TUBE["A"]))),
      ("Wb ÷ m² = T", div(INNER["Wb"], INNER["m²"])), ("H × F = s²", mul(TUBE["H"], TUBE["F"])),
      ("A × s ÷ V = F", div(mul(TUBE["A"], INNER["s"]), TUBE["V"])), ("V × s ÷ A = H", div(mul(TUBE["V"], INNER["s"]), TUBE["A"]))]
print()
for t, r in ex:
    print(f"{t:<20} 指数 {r} → {NAME.get(r, '名前なし（平方根を取ると s）' if r == (0, 0, 2, 0) else '名前なし')}")

# 接頭辞の組と、小さい値で残る有効桁（整数部 1 桁以上か 0 を 1 つ置く）。表示は 8 桁（2027-01-01、二者 DR の問い 13）。7 桁は同じ日の 17:55 の答え
for D in (8, 7):
  print(f"\n値の大きさごとの、表示に残る有効桁（{D} 桁の管）")
  sets = {"µ〜M（いまの決まり）": [-6, -3, 0, 3, 6], "n を足す": [-9, -6, -3, 0, 3, 6], "P をピコとして足す": [-12, -9, -6, -3, 0, 3, 6]}
  for name, ps in sets.items():
    out = []
    for e in (-13, -12, -9, -6, 0, 6, 12, 13, 14):
        best = 0
        for p in ps:
            k = e - p                      # 接頭辞を付けた後の先頭の桁の位置
            if 0 <= k <= D - 1: best = max(best, D)
            elif k < 0 and -k <= D - 1: best = max(best, D + k)   # 0.00…の後に残る桁
        out.append(f"10^{e}: {best}")
    print(f"    {name:<18} " + "、".join(out))
print("\n組み合わせの数: 5 × 8 =", 5 * 8, "、n を足すと", 6 * 8, "、P も足すと", 7 * 8, "。ほかに単独の %・°C・K と、両方消灯")

# 命令語の幅で変わること（操作 5 bit、レジスタ指定 3 bit × 2 を除いた残りの例）
print("\n命令語の幅で変わること")
for W in (16, 24, 32):
    r, d = W - 11, W - 8
    print(f"  {W} bit: {W // 8} バイト、残り {r} bit（符号付き {-2**(r-1):,}〜{2**(r-1)-1:,}、BCD {r // 4} 桁）、分岐の変位 {d} bit（±{2**(d-1):,} 語）")
