"""桁直列案の部品配分と電流の感度。試験条件は docs/DECIMAL_COST.md 参照。"""


# 型番末尾ごとに ICC 最大（25 ℃・共通温度範囲、µA）と CPD 代表（pF/個）。
PARTS = {
    "574": (8, 80, 93 * 8),
    "193": (8, 80, 40),
    "244": (8, 160, 40 * 8),
    "138": (8, 80, 85),
    "283": (8, 80, 70),
    "86": (2, 20, 35 * 4),
    "00": (2, 20, 20 * 4),
}


def index_bits(p):
    return (2 * p + 2 - 1).bit_length()


def estimate(control_gates, counter_units=1, *, digit_gates=24):
    """SRAM 込みの個数、ロジックのみの静止 2 条件と CPD 合計。既定は初回配分。"""
    blocks = [
        {"574": 4, "283": 2, "86": 1, "00": (digit_gates + 3) // 4},
        {"574": 3, "193": 6, "244": 3},
        {"574": 2, "193": 7, "00": 4},
        {"574": 4, "00": 6},
        {"574": 4, "00": 2},
        {"574": 3, "138": 6, "00": (control_gates + 3) // 4},
    ]
    packages, room, full, pf = 1, 0, 0, 0
    for block in blocks:
        for part, n in block.items():
            i25, imax, c = PARTS[part]
            packages += n
            room += n * i25
            full += n * imax
            pf += n * c * (counter_units if part == "193" else 1)
    return packages, room, full, pf


def dynamic_na(pf, khz):
    return pf * 5 * khz


def check():
    assert [index_bits(p) for p in (8, 12, 16)] == [5, 5, 6]
    assert estimate(96) == (88, 438, 4620, 20510)
    assert [estimate(g)[0] for g in (64, 97, 128)] == [80, 89, 96]
    assert dynamic_na(estimate(96, 4)[3], 100) == 11_035_000
    assert dynamic_na(100 * 20, 100) == 1_000_000


if __name__ == "__main__":
    check()
    for p in (8, 12, 16):
        print(f"P={p}: {2*p+2} bytes, {index_bits(p)} bits")
    print("NAND IC ICC25_uA ICCrange_uA pF mA_10kHz mA_100kHz")
    for gates in (64, 96, 128):
        data = estimate(gates)
        print(gates, *data, *(dynamic_na(data[3], f) / 1e6 for f in (10, 100)))
    _, _, full, pf = estimate(96)
    base_na = full * 1000 + dynamic_na(pf + 100 * 20, 100)
    print("standby mA", (full + 20) / 1000)
    print("mixed mA", *(base_na / 1e6 + ram for ram in (10, 45)))
