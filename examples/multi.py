# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""MultiProgress with concurrent updates (port of ``examples/multi.rs``)."""

import threading
import time

from mpb import MultiProgress, ProgressBar, progress_style_with_template

from .support import Rng, sleep_ms


def main() -> None:
    mp = MultiProgress()
    style = progress_style_with_template(
        "[{elapsed_precise}] {bar:40.cyan/blue} {pos:>7}/{len:7} {msg}"
    )
    style.set_progress_chars("##-")

    count = 200
    todo = mp.add(ProgressBar(count))
    todo.set_style(style)
    todo.set_message("todo")

    finished = mp.add(ProgressBar(count))
    finished.set_style(style)
    finished.set_message("finished")

    fast = mp.insert_after(finished, ProgressBar(1024))
    fast.set_style(style)

    mp.println("starting!")

    def run_fast_bar() -> None:
        for i in range(1024):
            sleep_ms(2)
            fast.set_message(f"item #{i + 1}")
            fast.inc(1)
        mp.println("pb3 is done!")
        fast.finish_with_message("done")

    fast_thread = threading.Thread(target=run_fast_bar)
    fast_thread.start()

    inner_threads: list[threading.Thread] = []
    for i in range(count):
        sleep_ms(15)
        if i == count // 3:
            time.sleep(2.0)
        todo.inc(1)

        def run_slow_bar(bar: ProgressBar = finished, seed: int = 0x2000 + i) -> None:
            rng = Rng(seed)
            sleep_ms(rng.range(1000, 5000))
            bar.inc(1)

        thread = threading.Thread(target=run_slow_bar)
        thread.start()
        inner_threads.append(thread)

    todo.finish_with_message("all jobs started")
    for thread in inner_threads:
        thread.join()
    fast_thread.join()
    finished.finish_with_message("all jobs done")
    mp.clear()


if __name__ == "__main__":
    main()
