// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

const std = @import("std");
const u = @import("util.zig");
const mpb = u.mpb;

const PACKAGES = [_][]const u8{
    "fs-events",
    "my-awesome-module",
    "emoji-speaker",
    "wrap-ansi",
    "stream-browserify",
    "acorn-dynamic-import",
};

const COMMANDS = [_][]const u8{
    "cmake .",
    "make",
    "make clean",
    "gcc foo.c -o foo",
    "gcc bar.c -o bar",
    "./helper.sh rebuild-cache",
    "make all-clean",
    "make test",
};

fn stage(io: std.Io, environ: *const std.process.Environ.Map, label: []const u8, emoji: []const u8, fallback: []const u8, suffix: []const u8) void {
    const text = mpb.style.applyStyle(label, "bold.dim");
    u.printFmt(io, "{s} {s}{s}", .{ text, mpb.term_like.emojiOrFallback(environ, emoji, fallback), suffix });
}

pub fn run(io: std.Io, environ: *const std.process.Environ.Map) !void {
    var rng = u.Rng.init(0x7A11);
    const started = mpb.util.nowNs();

    var spinner_style = try mpb.ProgressStyle.withTemplate("{prefix:.bold.dim} {spinner} {wide_msg}");
    spinner_style.tickChars("⠁⠂⠄⡀⢀⠠⠐⠈ ");

    stage(io, environ, "[1/4]", "🔍  ", "", "Resolving packages...");
    stage(io, environ, "[2/4]", "🚚  ", "", "Fetching packages...");
    stage(io, environ, "[3/4]", "🔗  ", "", "Linking dependencies...");

    const deps: u64 = 1232;
    {
        var pb = mpb.ProgressBar.new(deps);
        defer pb.deinit();
        for (0..deps) |_| {
            u.sleepMs(io, 3);
            pb.inc(1);
        }
        pb.finishAndClear();
    }

    stage(io, environ, "[4/4]", "📃  ", "", "Building fresh packages...");

    var mp = mpb.MultiProgress.init();
    defer mp.deinit();

    var bars: [4]mpb.ProgressBar = undefined;
    for (&bars, 0..) |*bar, i| {
        const count = rng.range(30, 80);
        bar.* = mp.add(mpb.ProgressBar.new(count));
        bar.setStyle(spinner_style);
        const prefix = std.fmt.allocPrint(u.allocator, "[{d}/?]", .{i + 1}) catch "";
        bar.setPrefix(prefix);
    }
    defer {
        for (&bars) |*bar| bar.deinit();
    }

    const counts = [_]u64{ bars[0].length().?, bars[1].length().?, bars[2].length().?, bars[3].length().? };

    var threads: [bars.len]std.Thread = undefined;
    for (&bars, 0..) |*bar, i| {
        threads[i] = try std.Thread.spawn(.{}, packageWorker, .{ io, bar.clone(), counts[i], 0x1000 + i });
    }
    for (threads) |thread| thread.join();
    mp.clear();

    u.printFmt(io, "{s} Done in {s}", .{
        mpb.term_like.emojiOrFallback(environ, "✨ ", ":-)"),
        mpb.format.humanDuration(u.allocator, mpb.util.nowNs() - started, false),
    });
}

fn packageWorker(io: std.Io, bar_handle: mpb.ProgressBar, count: u64, seed: u64) void {
    var bar = bar_handle;
    defer bar.deinit();

    var rng = u.Rng.init(seed);
    const package = rng.pick(&PACKAGES);
    var step: u64 = 0;
    while (step < count) : (step += 1) {
        const command = rng.pick(&COMMANDS);
        u.sleepMs(io, rng.range(25, 200));
        const message = std.fmt.allocPrint(u.allocator, "{s}: {s}", .{ package, command }) catch "";
        bar.setMessage(message);
        bar.inc(1);
    }
    bar.finishWithMessage("waiting...");
}
