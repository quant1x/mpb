// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

//! Small helpers shared by the Zig examples (the Rust examples use `rand`,
//! `thread::sleep` and `println!`; these are the Zig equivalents).

const std = @import("std");
pub const mpb = @import("mpb");

pub fn raiseTimerResolution() void {
    mpb.util.beginTimerResolution();
}

pub fn restoreTimerResolution() void {
    mpb.util.endTimerResolution();
}

pub const allocator = mpb.util.allocator;

pub fn sleepMs(io: std.Io, ms: u64) void {
    _ = io;
    mpb.util.sleepMicros(ms * std.time.us_per_ms);
}

pub fn sleepSecs(io: std.Io, seconds: u64) void {
    _ = io;
    mpb.util.sleepMicros(seconds * std.time.us_per_s);
}

var stdout_term: ?mpb.term_like.StdTerm = null;

pub fn print(io: std.Io, text: []const u8) void {
    _ = io;
    if (stdout_term == null) {
        stdout_term = mpb.term_like.StdTerm.init(std.Io.File.stdout(), .stdout, false);
    }
    stdout_term.?.writeStr(text);
}

pub fn println(io: std.Io, text: []const u8) void {
    print(io, text);
    print(io, "\n");
}

pub fn printFmt(io: std.Io, comptime fmt: []const u8, args: anytype) void {
    const text = std.fmt.allocPrint(allocator, fmt, args) catch return;
    println(io, text);
}

/// Deterministic replacement for `rand`: a 64-bit LCG.
pub const Rng = struct {
    state: u64,

    pub fn init(seed: u64) Rng {
        return .{ .state = seed };
    }

    pub fn next(self: *Rng) u64 {
        self.state = self.state *% 6364136223846793005 +% 1442695040888963407;
        return self.state >> 33;
    }

    /// `random_range(min..max)`, i.e. min inclusive, max exclusive.
    pub fn range(self: *Rng, min: u64, max: u64) u64 {
        if (max <= min) return min;
        return min + self.next() % (max - min);
    }

    pub fn pick(self: *Rng, items: []const []const u8) []const u8 {
        return items[self.next() % items.len];
    }
};

/// Format a duration like Rust's `Duration` `{:?}`.
pub fn debugDuration(ns: i96) []const u8 {
    const n: u64 = if (ns > 0) @intCast(ns) else 0;
    if (n >= 1_000_000_000) {
        return formatDebugUnit(n / 1_000_000_000, n % 1_000_000_000, 100_000_000, 9, "s");
    }
    if (n >= 1_000_000) {
        return formatDebugUnit(n / 1_000_000, n % 1_000_000, 100_000, 6, "ms");
    }
    if (n >= 1000) {
        return formatDebugUnit(n / 1000, n % 1000, 100, 3, "µs");
    }
    return std.fmt.allocPrint(allocator, "{d}ns", .{n}) catch "";
}

fn formatDebugUnit(int_part: u64, rem: u64, divisor: u64, limit: usize, unit: []const u8) []const u8 {
    var buf: [9]u8 = undefined;
    var pos: usize = 0;
    var part = rem;
    var div = divisor;
    while (part > 0 and pos < limit) {
        buf[pos] = @intCast('0' + part / div);
        part %= div;
        div /= 10;
        pos += 1;
    }
    if (pos == 0) {
        return std.fmt.allocPrint(allocator, "{d}{s}", .{ int_part, unit }) catch "";
    }
    return std.fmt.allocPrint(allocator, "{d}.{s}{s}", .{ int_part, buf[0..pos], unit }) catch "";
}
