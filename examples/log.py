# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Progress updates interleaved with log lines (port of ``examples/log.rs``)."""

from mpb import ProgressBar

from .support import sleep_ms


def main() -> None:
    pb = ProgressBar(100)
    for i in range(100):
        sleep_ms(25)
        pb.println(f"[+] finished #{i}")
        pb.inc(1)
    pb.finish_with_message("done")


if __name__ == "__main__":
    main()
