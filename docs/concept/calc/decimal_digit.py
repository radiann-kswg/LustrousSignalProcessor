"""桁直列の十進加減算案。Python 3、prove() のみ z3-solver を使う。"""


def digit(a, b, c, sub):
    """BCD 2 桁と繰上り／借り、減算指定から、結果、繰上り／借り、ゼロ、有効、NAND 数を返す。"""
    gates = 0

    def nand(x, y):
        nonlocal gates
        gates += 1
        return 1 ^ (x & y)

    def inv(x):
        return nand(x, x)

    def bit(x, i):
        return (x >> i) & 1

    def decimal(x):
        low = nand(inv(bit(x, 2)), inv(bit(x, 1)))
        return nand(bit(x, 3), low)

    valid = inv(nand(decimal(a), decimal(b)))
    # 86 の 4 回路で B を条件反転。5 本目の XOR は NAND に展開。
    t = nand(c, sub)
    cin = nand(nand(c, t), nand(sub, t))
    rhs = sum((bit(b, i) ^ sub) << i for i in range(4))
    raw = a + rhs + cin                         # 第 1 の 283
    no_carry = inv(bit(raw, 4))
    over = nand(no_carry, decimal(raw))
    add_n = nand(inv(sub), over)
    borrow_n = nand(sub, no_carry)
    flag = nand(add_n, borrow_n)
    correction = (inv(borrow_n) << 3) | (inv(add_n) << 2) | (flag << 1)
    d = (raw + correction) & 15                 # 第 2 の 283、下位 4 bit のみ
    z0, z1, z2, z3 = [inv(bit(d, i)) for i in range(4)]
    zero = inv(nand(inv(nand(z0, z1)), inv(nand(z2, z3))))
    return d, flag, zero, valid, gates


def table_word(address):
    """別案。上位から減算、繰上り／借り、B、A の 10 bit で引く。"""
    control, a = divmod(address, 16)
    mode, b = divmod(control, 16)
    sub, c = divmod(mode, 2)
    if max(a, b) > 9:
        return 0
    q, d = divmod(a - (b+c) if sub else a + b + c, 10)
    return 64 + 32 * (d == 0) + 16 * abs(q) + d


def prove():
    """符号なし 5 bit の結線と、整数の十進の桁の条件を別々に照合する。"""
    import z3 as z
    a, b, c, sub = z.BitVecs("a b c sub", 5)
    d, flag, zero, valid, count = digit(a, b, c, sub)
    x, y, carry = map(z.BV2Int, (a, b, c))
    value = z.If(sub == 1, x - y - carry, x + y + carry)
    legal = z.And(x < 10, y < 10)
    solver = z.Solver()
    solver.add(z.ULE(a, 15), z.ULE(b, 15), z.ULE(c, 1), z.ULE(sub, 1))

    def mismatch(f):
        return z.Or((valid == 1) != legal,
                    z.And(legal, z.Or(z.BV2Int(d) != value % 10,
                                      (f == 1) != z.Or(value < 0, value >= 10),
                                      (zero == 1) != (value % 10 == 0))))

    assert solver.check(mismatch(flag)) == z.unsat
    assert solver.check(mismatch(flag ^ 1)) == z.sat
    print("NAND", count, "mismatch unsat, reversed flag sat")
