# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Ticker-driven progress bar (port of ``examples/tokio.rs``).

Rust drives a tokio interval; this port expresses the same 5 ms cadence with
a plain sleep loop.
"""

from mpb import ProgressBar

from .support import sleep_ms


def main() -> None:
    steps = 1024
    pb = ProgressBar(steps)

    for _ in range(steps):
        sleep_ms(5)
        pb.inc(1)

    pb.finish()


if __name__ == "__main__":
    main()
