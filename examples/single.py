# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""The simplest single progress bar (port of ``examples/single.rs``)."""

from mpb import ProgressBar

from .support import sleep_ms


def main() -> None:
    pb = ProgressBar(1024)
    for _ in range(1024):
        sleep_ms(5)
        pb.inc(1)
    pb.finish_with_message("done")


if __name__ == "__main__":
    main()
