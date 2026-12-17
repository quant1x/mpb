# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Five independently advancing bars (port of ``examples/finebars.rs``)."""

import threading

from mpb import MultiProgress, ProgressBar, progress_style_with_template

from .support import Rng, sleep_ms

STYLES = [
    ("Rough bar:", "█  ", "red"),
    ("Fine bar: ", "█▉▊▋▌▍▎▏  ", "yellow"),
    ("Vertical: ", "█▇▆▅▄▃▂▁  ", "green"),
    ("Fade in:  ", "█▓▒░  ", "blue"),
    ("Blocky:   ", "█▛▌▖  ", "magenta"),
]


def main() -> None:
    mp = MultiProgress()
    threads: list[threading.Thread] = []

    for index, (prefix, chars, color) in enumerate(STYLES):
        pb = mp.add(ProgressBar(512))
        style = progress_style_with_template(f"{{prefix:.bold}}▕{{bar:.{color}}}▏{{msg}}")
        style.set_progress_chars(chars)
        pb.set_style(style)
        pb.set_prefix(prefix)

        def work(bar: ProgressBar = pb, seed: int = 0x1000 + index) -> None:
            rng = Rng(seed)
            wait = rng.range(10, 30)
            for i in range(512):
                sleep_ms(wait)
                bar.inc(1)
                bar.set_message(f"{100 * i // 512:3d}%")
            bar.finish_with_message("100%")

        thread = threading.Thread(target=work)
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()


if __name__ == "__main__":
    main()
