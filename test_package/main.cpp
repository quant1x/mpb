// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// conan 包验收：只用公共头与导出目标，走一遍单进度条的基本路径。
// 绘制目标用 hidden，测试运行时不往终端写控制序列。
#include <cstdint>
#include <cstdio>

#include <mpb/mpb.h>

int main() {
    auto pb = mpb::ProgressBar::with_draw_target(std::uint64_t{16}, mpb::hidden_draw_target());
    pb->set_style(mpb::progress_style_with_template("{wide_bar} {pos}/{len}"));
    for (int i = 0; i < 16; ++i) {
        pb->inc(1);
    }
    pb->finish_with_message("done");

    std::printf("mpb/%s ok\n", mpb::version().c_str());
    return 0;
}
