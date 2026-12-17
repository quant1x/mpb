// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

#pragma once
#ifndef MPB_EXAMPLES_SUPPORT_H
#define MPB_EXAMPLES_SUPPORT_H 1

#include <chrono>
#include <cstdint>
#include <string>

namespace examples {

    // Deterministic replacement for rand: a 64-bit LCG (matches support.rs).
    class Rng {
    public:
        explicit Rng(std::uint64_t seed) : state_(seed) {}

        std::uint64_t next() {
            state_ = state_ * 6364136223846793005ULL + 1442695040888963407ULL;
            return state_ >> 33;
        }

        // min..max, upper bound exclusive.
        std::uint64_t range(std::uint64_t min, std::uint64_t max) {
            if (max <= min)
                return min;
            return min + next() % (max - min);
        }

        template <typename Container>
        const typename Container::value_type &pick(const Container &items) {
            return items[next() % items.size()];
        }

    private:
        std::uint64_t state_;
    };

    inline std::string fraction_digits(std::uint64_t part, std::uint64_t divisor, std::size_t limit) {
        std::string out;
        while (part > 0 && out.size() < limit) {
            out.push_back(static_cast<char>('0' + part / divisor));
            part %= divisor;
            divisor /= 10;
        }
        return out;
    }

    // Format a duration like Rust's Duration Debug ({:?}).
    inline std::string debug_duration(std::chrono::nanoseconds d) {
        const std::uint64_t ns = d.count() > 0 ? static_cast<std::uint64_t>(d.count()) : 0;
        if (ns >= 1000000000ULL) {
            const auto secs = ns / 1000000000ULL;
            const auto frac = fraction_digits(ns % 1000000000ULL, 100000000ULL, 9);
            return frac.empty() ? std::to_string(secs) + "s" : std::to_string(secs) + "." + frac + "s";
        }
        if (ns >= 1000000ULL) {
            const auto millis = ns / 1000000ULL;
            const auto frac   = fraction_digits(ns % 1000000ULL, 100000ULL, 6);
            return frac.empty() ? std::to_string(millis) + "ms" : std::to_string(millis) + "." + frac + "ms";
        }
        if (ns >= 1000ULL) {
            const auto micros = ns / 1000ULL;
            const auto frac   = fraction_digits(ns % 1000ULL, 100ULL, 3);
            return frac.empty() ? std::to_string(micros) + "µs" : std::to_string(micros) + "." + frac + "µs";
        }
        return std::to_string(ns) + "ns";
    }

}  // namespace examples

#endif  // MPB_EXAMPLES_SUPPORT_H
