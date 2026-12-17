// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/cargo.rs：模拟 cargo 编译输出（不真的调用 cargo）。
#include <array>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <mutex>
#include <optional>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

#include "mpb.h"
#include "support.h"

namespace {

    struct Crate {
        std::string name;
        std::string version;
    };

    const std::vector<Crate> crates = {
        {"console", "v0.14.1"},
        {"lazy_static", "v1.4.0"},
        {"libc", "v0.2.93"},
        {"regex", "v1.4.6"},
        {"regex-syntax", "v0.6.23"},
        {"terminal_size", "v0.1.16"},
        {"libc", "v0.2.93"},
        {"unicode-width", "v0.1.8"},
        {"lazy_static", "v1.4.0"},
        {"number_prefix", "v0.4.0"},
        {"regex", "v1.4.6"},
        {"rand", "v0.8.3"},
        {"getrandom", "v0.2.2"},
        {"cfg-if", "v1.0.0"},
        {"libc", "v0.2.93"},
        {"rand_chacha", "v0.3.0"},
        {"ppv-lite86", "v0.2.10"},
        {"rand_core", "v0.6.2"},
        {"getrandom", "v0.2.2"},
        {"rand_core", "v0.6.2"},
        {"tokio", "v1.5.0"},
        {"bytes", "v1.0.1"},
        {"pin-project-lite", "v0.2.6"},
        {"slab", "v0.4.3"},
        {"indicatif", "v0.15.0"},
    };

    constexpr std::size_t kWorkers = 4;

    std::string green_bold(const std::string &text) {
        return "\x1b[1;32m" + text + "\x1b[0m";
    }

    std::string padded_label(const std::string &label) {
        std::ostringstream out;
        out << std::setw(12) << std::right << label;
        return out.str();
    }

}  // namespace

int run_cargo(int argc, char **argv) {
    (void)argc;
    (void)argv;
    using namespace std::chrono_literals;
    const auto started = std::chrono::steady_clock::now();

    std::string tpl = "{prefix:>12.cyan.bold} [{bar:57}] {pos}/{len}";
    if (mpb::stdout_term()->width() > 80) {
        tpl += " {wide_msg}";
    }

    auto pb    = mpb::ProgressBar::make(crates.size());
    auto style = mpb::progress_style_with_template(tpl);
    style.set_progress_chars("=> ");
    pb->set_style(std::move(style));
    pb->set_prefix("Building");

    std::mutex                                       mu;
    std::size_t                                      next_index = 0;
    std::array<std::optional<std::size_t>, kWorkers> processing;
    examples::Rng                                    rng(0xC0FFEE);

    std::vector<std::thread> workers;
    for (std::size_t slot = 0; slot < kWorkers; ++slot) {
        workers.emplace_back([&, slot] {
            while (true) {
                std::size_t   index = 0;
                std::string   message;
                std::uint64_t wait = 0;
                {
                    std::lock_guard<std::mutex> lock(mu);
                    if (next_index >= crates.size())
                        break;
                    index            = next_index++;
                    processing[slot] = index;

                    for (const auto &current : processing) {
                        if (current.has_value()) {
                            if (!message.empty())
                                message += ", ";
                            message += crates[*current].name;
                        }
                    }

                    if (index + 1 == crates.size()) {
                        wait = rng.range(1000, 2000);
                    } else {
                        wait = rng.range(250, 1000);
                    }
                }

                pb->set_message(message);
                const auto &crate = crates[index];
                pb->println(green_bold(padded_label("Compiling")) + " " + crate.name + " " + crate.version);
                mpb::sleep_for(std::chrono::milliseconds(wait));
                pb->inc(1);
            }
        });
    }
    for (auto &worker : workers)
        worker.join();

    pb->finish_and_clear();

    const auto elapsed = std::chrono::duration_cast<mpb::Duration>(std::chrono::steady_clock::now() - started);
    std::cout << green_bold(padded_label("Finished")) << " dev [unoptimized + debuginfo] target(s) in "
              << mpb::human_duration(elapsed) << '\n';
    return 0;
}
