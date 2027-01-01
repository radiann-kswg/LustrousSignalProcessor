"""3 機種の要件案の数値を整数と有理数で検算する。実機の精度は扱わない。"""
from fractions import Fraction


# 語長、十進桁数案、最大の正整数、分数加減算の作業桁数、20 V 幅の理想 1 LSB (nV)
CASES = (
    (16, 8, 32767, 17, "305175.781250"),
    (24, 12, 8388607, 25, "1192.092896"),
    (32, 16, 2147483647, 33, "4.656613"),
)


def check(width, precision, maximum, digits, step_nv):
    minimum = -maximum - 1
    assert minimum == -(1 << (width - 1))
    span = maximum - minimum
    assert span == (1 << width) - 1
    assert span.bit_length() + 1 == width + 1
    step = Fraction(20 * 10**9, span + 1)
    assert abs(step - Fraction(step_nv)) <= Fraction(1, 2 * 10**6)
    limit = 10**precision - 1
    assert 10**(digits - 1) <= 2 * limit**2 < 10**digits
    assert 4 * precision == 2 * width
    # 補足資料の十進表現案。符号等は実数 10 bit、分数 4 bit。
    sizes = (4 * precision + 10, 8 * precision + 4, 4 * digits)
    assert tuple((size - 1) // width + 1 for size in sizes) == (3, 5, 5)
    for power, first_width in [(8, 24), (12, 32)]:
        assert (10**power <= limit) == (width >= first_width)
    print(f"{width} bit: {precision} digits, {digits} intermediate, {step_nv} nV/LSB")


def check_units():
    # 有理数で V・A・Ω を照合。電力は内部の値だけを調べる。
    voltage, current, resistance = 12, Fraction(8, 1000), 1500
    assert Fraction(voltage, resistance) == current
    assert resistance * current == voltage
    assert voltage / current == resistance
    assert voltage * current == current**2 * resistance == Fraction(voltage**2, resistance)
    assert voltage * current == Fraction(96, 1000)
    assert voltage * (-current) == Fraction(-96, 1000)
    assert voltage * 0 == 0
    assert 123456789 - 123456788 == 1
    assert round(123456789, -1) == round(123456788, -1)
    assert Fraction(1, 2000) == Fraction("0.0005")  # S
    assert Fraction("0.001") * Fraction("0.002") / 2 == Fraction("0.000001")  # F
    assert 1 * Fraction("0.002") / Fraction("0.5") == Fraction("0.004")  # H
    assert 250 / Fraction("0.25") == 1000 == 1 / Fraction("0.001")  # Hz
    assert Fraction("0.000002") / Fraction("0.001") == Fraction("0.002")  # T
    assert 100 * Fraction(250, 1000) == 25
    assert 25 + Fraction("273.15") == Fraction("298.15")


def check_scales(width, precision):
    # n は 47 n、ほかは 1 基準単位。先頭 0 も 1 管を使う。
    examples = {"n": "47", "µ": "1000000", "m": "1000", "": "1", "k": "0.001", "M": "0.000001"}
    scales = {"n": -9, "µ": -6, "m": -3, "": 0, "k": 3, "M": 6}
    cases = set()
    for unit in ("A", "V", "Ω", "S", "F", "H", "Hz", "T"):
        for prefix, exponent in scales.items():
            source = Fraction("0.000000047") if prefix == "n" else 1
            scaled = source / Fraction(10)**exponent
            assert scaled == Fraction(examples[prefix])
            assert scaled * Fraction(10)**exponent == source
            assert len(examples[prefix].replace(".", "")) <= min(8, precision)
            cases.add(prefix + unit)
    assert len(cases) == 48
    # 1.25 V は MV 固定だと整数部の 0 を含めて 9 桁。V に戻すと収まる。
    assert Fraction("0.00000125") * 10**6 == Fraction("1.25")
    assert len("0.00000125".replace(".", "")) > 8 >= len("1.25".replace(".", ""))
    assert len("12000000") == 8  # 12 V を µV に固定した場合
    assert len("1000000000") > 8  # 1 V を nV に固定すると収まらない
    assert width // 8 in (2, 3, 4)
    for n in (0, -1, -(1 << (width - 1)), (1 << (width - 1)) - 1):
        octets = n.to_bytes(width // 8, "big", signed=True)
        assert int.from_bytes(octets, "big", signed=True) == n
    print(f"{width} bit: {len(cases)} unit/scale pairs, 4 signed input examples")


if __name__ == "__main__":
    for case in CASES:
        check(*case)
        check_scales(*case[:2])
    check_units()
