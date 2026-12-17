# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Shared helpers for the Python examples (port of ``support.rs``)."""

from __future__ import annotations

import time
from collections.abc import Sequence
from typing import TypeVar

_T = TypeVar("_T")
_U64_MASK = (1 << 64) - 1


class Rng:
    """Deterministic replacement for ``rand``: a 64-bit LCG."""

    def __init__(self, seed: int) -> None:
        self.state = seed & _U64_MASK

    def next(self) -> int:
        self.state = (self.state * 6364136223846793005 + 1442695040888963407) & _U64_MASK
        return self.state >> 33

    def range(self, min_value: int, max_value: int) -> int:
        """``min_value..max_value``, upper bound exclusive."""
        if max_value <= min_value:
            return min_value
        return min_value + self.next() % (max_value - min_value)

    def pick(self, items: Sequence[_T]) -> _T:
        return items[self.next() % len(items)]


def sleep_ms(ms: int) -> None:
    time.sleep(ms / 1000.0)


def _fraction_digits(fraction: int, divisor: int, limit: int) -> str:
    digits: list[str] = []
    while fraction > 0 and len(digits) < limit:
        digits.append(str(fraction // divisor))
        fraction %= divisor
        divisor //= 10
    return "".join(digits)


def debug_duration(seconds: float) -> str:
    """Format elapsed seconds like Rust's ``Duration`` ``{:?}``."""
    ns = max(0, round(seconds * 1_000_000_000))
    if ns >= 1_000_000_000:
        secs, rem = divmod(ns, 1_000_000_000)
        frac = _fraction_digits(rem, 100_000_000, 9)
        return f"{secs}.{frac}s" if frac else f"{secs}s"
    if ns >= 1_000_000:
        millis, rem = divmod(ns, 1_000_000)
        frac = _fraction_digits(rem, 100_000, 6)
        return f"{millis}.{frac}ms" if frac else f"{millis}ms"
    if ns >= 1_000:
        micros, rem = divmod(ns, 1_000)
        frac = _fraction_digits(rem, 100, 3)
        return f"{micros}.{frac}µs" if frac else f"{micros}µs"
    return f"{ns}ns"
