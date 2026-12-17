# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Yarn-style four-phase output (port of ``examples/yarnish.rs``)."""

import threading
import time

from mpb import (
    MultiProgress,
    ProgressBar,
    emoji_or_fallback,
    human_duration,
    progress_style_with_template,
)

from .support import Rng, sleep_ms

PACKAGES = [
    "fs-events",
    "my-awesome-module",
    "emoji-speaker",
    "wrap-ansi",
    "stream-browserify",
    "acorn-dynamic-import",
]

COMMANDS = [
    "cmake .",
    "make",
    "make clean",
    "gcc foo.c -o foo",
    "gcc bar.c -o bar",
    "./helper.sh rebuild-cache",
    "make all-clean",
    "make test",
]


def bold_dim(text: str) -> str:
    return "\x1b[1;2m" + text + "\x1b[0m"


def frames(text: str) -> list[str]:
    return list(text)


def main() -> None:
    rng = Rng(0x7A11)
    started = time.monotonic()

    looking_glass = emoji_or_fallback("🔍  ", "")
    truck = emoji_or_fallback("🚚  ", "")
    clip = emoji_or_fallback("🔗  ", "")
    paper = emoji_or_fallback("📃  ", "")
    sparkle = emoji_or_fallback("✨ ", ":-)")

    spinner_style = progress_style_with_template("{prefix:.bold.dim} {spinner} {wide_msg}")
    spinner_style.tick_strings_setting(frames("⠁⠂⠄⡀⢀⠠⠐⠈ "))

    print(f"{bold_dim('[1/4]')} {looking_glass}Resolving packages...")
    print(f"{bold_dim('[2/4]')} {truck}Fetching packages...")
    print(f"{bold_dim('[3/4]')} {clip}Linking dependencies...")

    deps = 1232
    pb = ProgressBar(deps)
    for _ in range(deps):
        sleep_ms(3)
        pb.inc(1)
    pb.finish_and_clear()

    print(f"{bold_dim('[4/4]')} {paper}Building fresh packages...")

    mp = MultiProgress()
    threads: list[threading.Thread] = []
    for i in range(4):
        count = rng.range(30, 80)
        bar = mp.add(ProgressBar(count))
        bar.set_style(spinner_style)
        bar.set_prefix(f"[{i + 1}/?]")

        def build_package(
            target: ProgressBar = bar, total: int = count, index: int = i
        ) -> None:
            local_rng = Rng(0x1000 + index)
            package = local_rng.pick(PACKAGES)
            for _ in range(total):
                command = local_rng.pick(COMMANDS)
                sleep_ms(local_rng.range(25, 200))
                target.set_message(f"{package}: {command}")
                target.inc(1)
            target.finish_with_message("waiting...")

        thread = threading.Thread(target=build_package)
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()
    mp.clear()

    print(f"{sparkle} Done in {human_duration(time.monotonic() - started)}")


if __name__ == "__main__":
    main()
