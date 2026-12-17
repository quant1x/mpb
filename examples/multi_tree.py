# -*- coding: UTF-8 -*-
# Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
# SPDX-License-Identifier: MIT

"""Tree-shaped MultiProgress (port of ``examples/multi-tree.rs``)."""

from dataclasses import dataclass

from mpb import MultiProgress, ProgressBar, progress_style_with_template

from .support import Rng, sleep_ms

PB_LEN = 32


@dataclass
class Elem:
    key: str
    index: int
    indent: int
    bar: ProgressBar


ELEMENTS = [
    Elem("jumps", 0, 1, ProgressBar(PB_LEN)),
    Elem("lazy", 1, 2, ProgressBar(PB_LEN)),
    Elem("the", 0, 0, ProgressBar(PB_LEN)),
    Elem("dog", 3, 3, ProgressBar(PB_LEN)),
    Elem("over", 2, 2, ProgressBar(PB_LEN)),
    Elem("brown", 1, 2, ProgressBar(PB_LEN)),
    Elem("quick", 1, 1, ProgressBar(PB_LEN)),
    Elem("a", 5, 3, ProgressBar(PB_LEN)),
    Elem("fox", 3, 3, ProgressBar(PB_LEN)),
]


def get_action(rng: Rng, tree: list[Elem]) -> tuple[bool, int] | None:
    """Return ``(add, idx)`` or ``None`` when the tree is complete."""
    list_len = len(tree)
    total_free = sum((e.bar.length() or 0) - e.bar.position() for e in tree)
    if total_free == 0 and list_len == len(ELEMENTS):
        return None
    if total_free == 0 and list_len < len(ELEMENTS):
        return True, list_len

    while True:
        k = rng.range(0, 17)
        if k == 0 and list_len < len(ELEMENTS):
            return True, list_len
        if list_len == 0:
            continue
        pos = k % list_len
        elem = tree[pos]
        if elem.bar.position() < (elem.bar.length() or 0):
            return False, pos


def main() -> None:
    mp = MultiProgress()
    style_main = progress_style_with_template("{bar:40.green/yellow} {pos:>4}/{len:4}")
    style_aux = progress_style_with_template("{spinner:.green} {msg} {pos:>4}/{len:4}")

    for elem in ELEMENTS:
        elem.bar.set_style(style_aux)

    pb_main = mp.add(ProgressBar(PB_LEN * len(ELEMENTS)))
    pb_main.set_style(style_main)

    tree: list[Elem] = []
    rng = Rng(0xA11CE)
    pb_main.tick()

    while True:
        sleep_ms(15)
        action = get_action(rng, tree)
        if action is None:
            pb_main.finish()
            break

        add, index = action
        if add:
            elem = ELEMENTS[index]
            bar = mp.insert(elem.index + 1, elem.bar)
            bar.set_message("  " * elem.indent + "  " + elem.key)
            tree.insert(elem.index, elem)
        else:
            elem = tree[index]
            elem.bar.inc(1)
            if elem.bar.position() >= (elem.bar.length() or 0):
                elem.bar.finish_with_message("  " * elem.indent + "✔ " + elem.key)
            pb_main.inc(1)

    print("===============================")
    print("the tree should be the same as:")
    for elem in tree:
        print("  " * elem.indent + "  " + elem.key)


if __name__ == "__main__":
    main()
