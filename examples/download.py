# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Simulated download (port of ``examples/download.rs``).

Demonstrates ``{bytes}/{total_bytes}`` and a custom ``eta`` key.
"""

from mpb import ProgressBar, progress_style_with_template

from .support import sleep_ms


def main() -> None:
    total_size = 231231231
    downloaded = 0

    pb = ProgressBar(total_size)
    style = progress_style_with_template(
        "{spinner:.green} [{elapsed_precise}] [{wide_bar:.cyan/blue}] "
        "{bytes}/{total_bytes} ({eta})"
    )
    style.with_key("eta", lambda state: f"{state.eta():.1f}s")
    style.set_progress_chars("#>-")
    pb.set_style(style)

    while downloaded < total_size:
        downloaded = min(downloaded + 223211, total_size)
        pb.set_position(downloaded)
        sleep_ms(12)

    pb.finish_with_message("downloaded")


if __name__ == "__main__":
    main()
