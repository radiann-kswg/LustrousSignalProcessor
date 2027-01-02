"""約分の次状態を 2 入力 NAND に展開して検査する。Python 3 + z3-solver。"""
import z3 as z

states = "COPY_R COPY_W PAD DIV POS A B CMP SUB PUT Q TOP ZERO".split()
C, P, F, H, S, L, R, K, T, D = z.Bools("C P F H S L R K T D")
select = z.Int("select")
cr, cw, pad, div, pos, a, b, cmp_, sub, put, q, top, zero = [
    select == i for i in range(len(states))]
gates = {}
inverse = {}


def nand(x, y):
    key = tuple(sorted((x.get_id(), y.get_id())))
    if key not in gates:
        gates[key] = z.Not(z.And(x, y))
    return gates[key]


def inv(x):
    if x.get_id() in inverse:
        return inverse[x.get_id()]
    y = nand(x, x)
    inverse[y.get_id()] = x
    return y


def both(x, y):
    return inv(nand(x, y))


def either(x, y):
    return nand(inv(x), inv(y))


# 仕様側。各行で条件から次の行名を一つだけ選ぶ。
rules = [
    "COPY_W", (C, "PAD", "COPY_R"), (P, "DIV", "PAD"), (F, "DIV", "POS"),
    "A", (H, (S, "SUB", "CMP"), "B"), (S, "SUB", "CMP"),
    (H, (L, (R, "Q", (K, "TOP", "POS")), "A"), "A"),
    "PUT", "A", (K, "TOP", "POS"), "ZERO",
    (T, "TOP", (D, "END", "DIV")),
]


def goes(rule, dest):
    if isinstance(rule, str):
        return z.BoolVal(rule == dest)
    condition, yes, no = rule
    return z.If(condition, goes(yes, dest), goes(no, dest))


# 結線側。1 状態に 1 ビット。STEP を許した区間だけを数える。
g = either(b, both(a, H))
u = both(cmp_, both(H, L))
v = either(q, both(u, inv(R)))
w = both(zero, inv(T))
outputs = [
    both(cw, inv(C)), cr, either(both(cw, C), both(pad, inv(P))),
    either(either(both(pad, P), both(div, F)), both(w, inv(D))),
    either(both(div, inv(F)), both(v, inv(K))),
    either(either(pos, put), both(cmp_, inv(u))), both(a, inv(H)),
    both(g, inv(S)), both(g, S), sub, both(u, R),
    either(both(v, K), both(zero, T)), top, both(w, D),
]
expected = [z.Or(*[z.And(select == i, goes(rule, dest))
                   for i, rule in enumerate(rules)]) for dest in states + ["END"]]


def mismatch(actual):
    solver = z.Solver()
    solver.add(select >= 0, select < len(states))
    solver.add(z.Or(*[x != y for x, y in zip(actual, expected, strict=True)]))
    return solver.check()


assert mismatch(outputs) == z.unsat
used = set()


def visit(node):
    if node.get_id() in used:
        return
    used.add(node.get_id())
    for child in node.children():
        visit(child)


for node in outputs:
    visit(node)
print("NAND", sum(n.get_id() in used for n in gates.values()), "cases", len(states)*2**10)
assert mismatch([z.substitute(x, (K, z.Not(K))) for x in outputs]) == z.sat
print("reversed K detected")
