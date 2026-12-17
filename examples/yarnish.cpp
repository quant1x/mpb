// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/yarnish.rs：模拟 yarn 安装的四段式输出。
#include <chrono>
#include <cstdint>
#include <iostream>
#include <memory>
#include <string>
#include <thread>
#include <vector>

#include "mpb.h"
#include "support.h"

namespace {

    const std::vector<std::string> packages = {
        "fs-events",
        "my-awesome-module",
        "emoji-speaker",
        "wrap-ansi",
        "stream-browserify",
        "acorn-dynamic-import",
    };

    const std::vector<std::string> commands = {
        "cmake .",
        "make",
        "make clean",
        "gcc foo.c -o foo",
        "gcc bar.c -o bar",
        "./helper.sh rebuild-cache",
        "make all-clean",
        "make test",
    };

    std::string bold_dim(const std::string &text) {
        return "\x1b[1;2m" + text + "\x1b[0m";
    }

    std::vector<std::string> frames(const std::string &text) {
        std::vector<std::string> out;
        for (std::size_t i = 0; i < text.size();) {
            const auto  byte   = static_cast<unsigned char>(text[i]);
            std::size_t length = 1;
            if ((byte & 0xE0) == 0xC0)
                length = 2;
            else if ((byte & 0xF0) == 0xE0)
                length = 3;
            else if ((byte & 0xF8) == 0xF0)
                length = 4;
            out.push_back(text.substr(i, length));
            i += length;
        }
        return out;
    }

}  // namespace

int run_yarnish(int argc, char **argv) {
    (void)argc;
    (void)argv;
    using namespace std::chrono_literals;
    examples::Rng rng(0x7A11);
    const auto    started = std::chrono::steady_clock::now();

    const std::string looking_glass = mpb::emoji_or_fallback("🔍  ", "");
    const std::string truck         = mpb::emoji_or_fallback("🚚  ", "");
    const std::string clip          = mpb::emoji_or_fallback("🔗  ", "");
    const std::string paper         = mpb::emoji_or_fallback("📃  ", "");
    const std::string sparkle       = mpb::emoji_or_fallback("✨ ", ":-)");

    auto spinner_style = mpb::progress_style_with_template("{prefix:.bold.dim} {spinner} {wide_msg}");
    spinner_style      = spinner_style.with_tick_strings(frames("⠁⠂⠄⡀⢀⠠⠐⠈ "));

    std::cout << bold_dim("[1/4]") << ' ' << looking_glass << "Resolving packages...\n";
    std::cout << bold_dim("[2/4]") << ' ' << truck << "Fetching packages...\n";
    std::cout << bold_dim("[3/4]") << ' ' << clip << "Linking dependencies...\n";

    constexpr int deps = 1232;
    auto          pb   = mpb::ProgressBar::make(deps);
    for (int i = 0; i < deps; ++i) {
        mpb::sleep_for(3ms);
        pb->inc(1);
    }
    pb->finish_and_clear();

    std::cout << bold_dim("[4/4]") << ' ' << paper << "Building fresh packages...\n";

    auto                     multi = mpb::MultiProgress::default_instance();
    std::vector<std::thread> threads;
    for (int i = 0; i < 4; ++i) {
        const auto count = static_cast<int>(rng.range(30, 80));
        auto       bar   = multi->add(mpb::ProgressBar::make(count));
        bar->set_style(spinner_style);
        bar->set_prefix("[" + std::to_string(i + 1) + "/?]");

        threads.emplace_back([bar, count, index = i] {
            examples::Rng local(0x1000 + static_cast<std::uint64_t>(index));
            const auto    package = local.pick(packages);
            for (int j = 0; j < count; ++j) {
                const auto command = local.pick(commands);
                mpb::sleep_for(std::chrono::milliseconds(local.range(25, 200)));
                bar->set_message(package + ": " + command);
                bar->inc(1);
            }
            bar->finish_with_message("waiting...");
        });
    }
    for (auto &thread : threads)
        thread.join();
    multi->clear();

    const auto elapsed = std::chrono::duration_cast<mpb::Duration>(std::chrono::steady_clock::now() - started);
    std::cout << sparkle << " Done in " << mpb::human_duration(elapsed) << '\n';
    return 0;
}
