// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/multi.rs：MultiProgress 并发更新 + Println。
#include <chrono>
#include <cstdint>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#include "mpb.h"
#include "support.h"

int run_multi(int argc, char **argv) {
    (void)argc;
    (void)argv;
    using namespace std::chrono_literals;

    auto multi = mpb::MultiProgress::default_instance();
    auto style = mpb::progress_style_with_template("[{elapsed_precise}] {bar:40.cyan/blue} {pos:>7}/{len:7} {msg}");
    style.set_progress_chars("##-");

    constexpr std::uint64_t count = 200;
    auto                    todo  = multi->add(mpb::ProgressBar::make(count));
    todo->set_style(style);
    todo->set_message("todo");

    auto finished = multi->add(mpb::ProgressBar::make(count));
    finished->set_style(style);
    finished->set_message("finished");

    auto fast = multi->insert_after(finished, mpb::ProgressBar::make(1024));
    fast->set_style(style);

    multi->println("starting!");

    std::thread fast_thread([multi, fast] {
        for (int i = 0; i < 1024; ++i) {
            mpb::sleep_for(2ms);
            fast->set_message("item #" + std::to_string(i + 1));
            fast->inc(1);
        }
        multi->println("pb3 is done!");
        fast->finish_with_message("done");
    });

    std::vector<std::thread> slow_threads;
    for (std::uint64_t i = 0; i < count; ++i) {
        mpb::sleep_for(15ms);
        if (i == count / 3) {
            mpb::sleep_for(2s);
        }
        todo->inc(1);
        slow_threads.emplace_back([finished, seed = 0x2000 + i] {
            examples::Rng rng(seed);
            mpb::sleep_for(std::chrono::milliseconds(rng.range(1000, 5000)));
            finished->inc(1);
        });
    }

    todo->finish_with_message("all jobs started");
    for (auto &thread : slow_threads)
        thread.join();
    fast_thread.join();
    finished->finish_with_message("all jobs done");
    multi->clear();
    return 0;
}
