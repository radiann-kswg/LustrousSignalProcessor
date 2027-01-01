"""INPUT_TIME の机上例。確定行を使い、実ポート・出力・記憶器には触れない。"""
import re
from fractions import Fraction


def require(condition):
    if not condition:
        raise ValueError("入力範囲または順序")


def value(base, digits, unit):
    """キーで確定した内容と VAL の共通処理。倍率を基準単位に戻す。"""
    match = re.fullmatch(r"([numkM]?)(A|V|Ohm|Hz|S|F|H|T)", unit)
    require(match is not None)
    prefix, physical = match.groups()
    if base == "10":
        require(re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", digits))
        number = Fraction(digits)
    else:
        require(base == "16" and re.fullmatch(r"[+-]?[0-9A-F]+", digits))
        number = Fraction(int(digits, 16))
    scale = {"n": -9, "u": -6, "m": -3, "": 0, "k": 3, "M": 6}
    return number * Fraction(10)**scale[prefix], physical


def receive(line, expected):
    kind, seq, target, base, digits, unit = line.split(",")
    require(kind == "VAL" and seq == str(expected) and target in ("X", "Y"))
    return target, value(base, digits, unit)


def word(width, base, digits):
    require(width in (16, 24, 32))
    if base == "16":
        require(len(digits) == width // 4 and re.fullmatch("[0-9A-F]+", digits))
    else:
        require(base == "10" and re.fullmatch("[0-9]+", digits))
    n = int(digits, int(base))
    require(n < 1 << width)
    return n


def stage(lines, width, capacity, first_seq):
    """転送全体を検査したら照合用の写しだけを返す。"""
    require(len(lines) >= 3)
    kind, seq, model, start, count = lines[0].split(",")
    require((kind, seq, model) == ("BEGIN", str(first_seq), str(width)))
    require(re.fullmatch("[0-9]+", start) and re.fullmatch("[0-9]+", count))
    start, count = int(start), int(count)
    require(len(lines) == count + 2 and start + count <= capacity)
    staged = {}
    for i, row in enumerate(lines[1:-1]):
        kind, seq, address, base, digits = row.split(",")
        require((kind, seq, address) == ("WORD", str(first_seq + i + 1), str(start + i)))
        staged[start + i] = word(width, base, digits)
    require(lines[-1] == f"END,{first_seq + count + 1}")
    return staged


def face(ticks, mode):
    """百分の一秒から、数字と右側 3 管の内容を求める。空白は消灯。"""
    require(mode in ("12", "24", "elapsed") and type(ticks) is int)
    require(0 <= ticks < (36000000 if mode == "elapsed" else 8640000))
    seconds, cs = divmod(ticks, 100)
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    if mode == "elapsed":
        # 8 桁の経過時間は 99 時間まで。日内時刻と別に数える。
        return f"{h:02}:{m:02}:{s:02}.{cs:02}", "   "
    marks = "   "
    if mode == "12":
        marks = " AM" if h < 12 else "P M"
        h = h % 12 or 12
    return f"  {h:02}:{m:02}:{s:02}", marks


def reject(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError(args)


if __name__ == "__main__":
    x, y = receive("VAL,1,X,10,12,V", 1), receive("VAL,2,Y,16,08,mA", 2)
    assert x == ("X", value("16", "C", "V")) == ("X", (12, "V"))
    assert y == ("Y", value("10", "8", "mA")) == ("Y", (Fraction(1, 125), "A"))
    assert x[1][0] / y[1][0] == 1500
    assert receive("VAL,3,X,16,FA,mV", 3) == ("X", (Fraction(1, 4), "V"))
    assert receive("VAL,4,X,10,47,nF", 4) == ("X", (Fraction(47, 10**9), "F"))
    for physical in ("A", "V", "Ohm", "S", "F", "H", "Hz", "T"):
        for prefix, magnitude in zip(("n", "u", "m", "", "k", "M"),
                                     ("1e-9", "1e-6", "0.001", "1", "1000", "1000000")):
            assert value("16", "1", prefix + physical) == (Fraction(magnitude), physical)
    for bad in ("pF", "PF", "NF"):
        reject(value, "10", "47", bad)
    for row in ("VAL,1,X,10,FA,V", "VAL,1,X,10,2", "VAL,2,X,10,2,V", "VAL,1,X,10,3,MVx"):
        reject(receive, row, 1)
    batch = ["BEGIN,4,24,0,2", "WORD,5,0,16,0000FA", "WORD,6,1,10,65536", "END,7"]
    for seq, row in enumerate(batch, 4):
        reject(receive, row, seq)
    assert stage(batch, 24, 2, 4) == {0: 250, 1: word(24, "16", "010000")}
    reject(stage, batch, 32, 2, 4)
    reject(stage, batch, 24, 1, 4)
    reject(stage, batch[:-1], 24, 2, 4)
    reject(stage, batch[:2] + [batch[1], batch[3]], 24, 2, 4)
    for width in (16, 24, 32):
        assert word(width, "16", "F" * (width // 4)) == (1 << width) - 1
        reject(word, width, "10", str(1 << width))
        reject(word, width, "16", "F" * (width // 4 - 1))
    assert [n.bit_length() for n in (3599999, 8639999, 86399999)] == [22, 24, 27]
    assert face(0, "12") == ("  12:00:00", " AM")
    assert face(4320000, "12") == ("  12:00:00", "P M")
    assert face(8639999, "24") == ("  23:59:59", "   ")
    assert face(502567, "elapsed") == ("01:23:45.67", "   ")
    assert face(3599999, "elapsed") == ("09:59:59.99", "   ")
    assert face(3600000, "elapsed") == ("10:00:00.00", "   ")
    assert face(35999999, "elapsed") == ("99:59:59.99", "   ")
    reject(face, 36000000, "elapsed")
    reject(face, 8640000, "24")
    for bad in (-1, 0.5, True):
        reject(face, bad, "elapsed")
    print("OK: values, program staging, clock and stopwatch")
