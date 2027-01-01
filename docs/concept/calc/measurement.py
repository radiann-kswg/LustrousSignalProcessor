"""計測器と演算機で共用する一回分の測定案。取得時刻は同一時計の整数目盛り。"""
from dataclasses import dataclass, replace
from fractions import Fraction


@dataclass(frozen=True)
class Key:
    generation: int
    trial: int
    channel: str
    unit: str
    scale: Fraction
    offset: Fraction
    clock: str


@dataclass(frozen=True)
class Reply:
    key: Key
    acquired: int
    status: str
    raw: int | None
    origin: str = "simulated"


class Trial:
    def __init__(self, key, first, last, low, high):
        if first > last or low > high or not key.scale:
            raise ValueError("測定条件")
        self.key = key
        self.first, self.last = first, last
        self.low, self.high = low, high
        self.result = None

    def receive(self, reply):
        if self.result is not None:
            return "closed"
        if reply.key != self.key:
            return "mismatch"
        if type(reply.acquired) is not int or not isinstance(reply.origin, str) or not reply.origin.strip():
            return "invalid"
        if not self.first <= reply.acquired <= self.last:
            return "time"
        if reply.status == "missing":
            return "missing"
        if reply.status not in ("ok", "range", "saturated"):
            return "invalid"
        if reply.status == "ok":
            if type(reply.raw) is not int:
                return "invalid"
            if not self.low <= reply.raw <= self.high:
                self.result = replace(reply, status="range")
                return "range"
        self.result = reply
        return reply.status

    @property
    def value(self):
        if self.result is None or self.result.status != "ok":
            return None
        return self.result.raw * self.key.scale + self.key.offset
