"""正の分子・分母を約分する 1 桁直列の状態表案。1 周が 1 クロック。"""
from collections import Counter

if __package__:
    from .decimal_digit import digit as bcd_digit
else:
    from decimal_digit import digit as bcd_digit

READ = {"COPY_R", "A", "B", "TOP"}
WRITE = {"COPY_W", "PAD", "PUT", "Q"}
ACTIVE = READ | WRITE | {"DIV", "POS", "CMP", "SUB", "ZERO"}
CHECK = {"COPY_W", "CMP", "SUB", "PUT", "Q", "ZERO"}


def control(state, *, start=False, ack=False, hold=False, timeout=False, reset=False,
            digit_valid=True):
    """境界での指示と OE_n, WE_n。STEP のときだけ run の 1 周を実行する案。"""
    if reset:
        return "IDLE", 1, 1
    if state == "IDLE":
        return ("COPY_R" if start and not hold else "IDLE"), 1, 1
    if state == "END":
        return ("IDLE" if ack else "END"), 1, 1
    if timeout or state not in ACTIVE or (state in CHECK and not digit_valid):
        return "FAULT", 1, 1
    if hold:
        return state, 1, 1
    return "STEP", int(state not in READ), int(state not in WRITE)


def checked_digit(state, a, b=0, borrow=0):
    """保持した桁を使う境界。1 入力の行は B と借りを 0 にして A を通す。"""
    if state not in CHECK or not (0 <= a < 16 and 0 <= b < 16 and borrow in (0, 1)):
        raise ValueError(f"{state}: 桁回路の入力範囲外")
    data, flag, _, valid, _ = bcd_digit(a, b, borrow, 1)
    if control(state, digit_valid=valid)[0] != "STEP":
        raise ValueError(f"{state}: 不正な BCD")
    return data, flag


def run(a, b, p=16):
    if p not in (8, 12, 16) or any(type(v) is not int or v <= 0 for v in (a, b)):
        raise ValueError("正整数 2 個と機種別の桁枠が必要")
    if a >= 10**(2*p+1) or b >= 10**(2*p):
        raise ValueError("作業幅超過")

    # 0,1 は原値、2,3 は写し、4,5 は割り戻した商。下位桁から置く。
    ram = [[None] * (2*p+2) for _ in range(6)]
    size = [0] * 6
    for k, v in enumerate((a, b)):
        size[k] = len(str(v))
        ram[k][:size[k]] = map(int, reversed(str(v)))

    visits = Counter()
    k = i = 0
    state = "COPY_R"
    while state != "END":
        visits[state] += 1
        if state == "COPY_R":
            data = ram[k][i]
            state = "COPY_W"
        elif state == "COPY_W":
            ram[k+2][i] = checked_digit(state, data)[0]
            i += 1
            if i == size[k]:
                size[k+2] = i
                i = 0
                k += 1
            state = "PAD" if k == 2 else "COPY_R"
            if k == 2:
                k = 0
        elif state == "PAD":
            ram[k][size[k]] = 0
            k += 1
            if k == 4:
                x, y = 2, 3
                state = "DIV"
        elif state == "DIV":
            m, n = size[x], size[y]
            assert m and n
            if m < n:
                assert x >= 2
                x, y = y, x
            else:
                shift = m - n
                state = "POS"
        elif state == "POS":
            digit = i = borrow = 0
            subtract = False
            state = "A"
        elif state == "A":
            left = ram[x][shift+i]
            right = 0
            state = "B" if i < n else ("SUB" if subtract else "CMP")
        elif state == "B":
            right = ram[y][i]
            state = "SUB" if subtract else "CMP"
        elif state == "CMP":
            _, borrow = checked_digit(state, left, right, borrow)
            if i < n:
                i += 1
                state = "A"
            elif not borrow:
                assert digit < 9
                subtract = True
                i = 0
                state = "A"
            elif x < 2:
                state = "Q"
            elif shift:
                shift -= 1
                state = "POS"
            else:
                i = m - 1
                state = "TOP"
        elif state == "SUB":
            data, borrow = checked_digit(state, left, right, borrow)
            state = "PUT"
        elif state == "PUT":
            ram[x][shift+i] = checked_digit(state, data)[0]
            if i < n:
                i += 1
            else:
                assert not borrow
                digit += 1
                subtract = False
                i = 0
            state = "A"
        elif state == "Q":
            ram[x+4][shift] = checked_digit(state, digit)[0]
            if digit and not size[x+4]:
                size[x+4] = shift + 1
            if shift:
                shift -= 1
                state = "POS"
            else:
                i = m - 1
                state = "TOP"
        elif state == "TOP":
            data = ram[x][i]
            state = "ZERO"
        elif state == "ZERO":
            data, _ = checked_digit(state, data)
            if not data and i:
                i -= 1
                state = "TOP"
            elif x >= 2:
                size[x] = i + 1 if data else 0
                x, y = (y, x) if data else (0, y)
                state = "DIV"
            else:
                assert not data
                state = "END" if x == 1 else "DIV"
                x += 1
        else:
            raise AssertionError(state)

    def result(k):
        assert size[k]
        return sum(v * 10**j for j, v in enumerate(ram[k][:size[k]]))

    return result(4), result(5), visits
