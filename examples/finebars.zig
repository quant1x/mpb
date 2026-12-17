// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

const std = @import("std");
const u = @import("util.zig");
const mpb = u.mpb;

const StyleSpec = struct { prefix: []const u8, chars: []const u8, color: []const u8 };

const STYLES = [_]StyleSpec{
    .{ .prefix = "Rough bar:", .chars = "█  ", .color = "red" },
    .{ .prefix = "Fine bar: ", .chars = "█▉▊▋▌▍▎▏  ", .color = "yellow" },
    .{ .prefix = "Vertical: ", .chars = "█▇▆▅▄▃▂▁  ", .color = "green" },
    .{ .prefix = "Fade in:  ", .chars = "█▓▒░  ", .color = "blue" },
    .{ .prefix = "Blocky:   ", .chars = "█▛▌▖  ", .color = "magenta" },
};

fn barWorker(io: std.Io, bar_handle: mpb.ProgressBar, seed: u64) void {
    var bar = bar_handle;
    defer bar.deinit();

    var rng = u.Rng.init(seed);
    const wait = rng.range(10, 30);
    var i: u64 = 0;
    while (i < 512) : (i += 1) {
        u.sleepMs(io, wait);
        bar.inc(1);
        const percent = std.fmt.allocPrint(u.allocator, "{d:>3}%", .{100 * i / 512}) catch "";
        bar.setMessage(percent);
    }
    bar.finishWithMessage("100%");
}

pub fn run(io: std.Io) !void {
    var mp = mpb.MultiProgress.init();
    defer mp.deinit();

    var bars: [STYLES.len]mpb.ProgressBar = undefined;
    for (STYLES, 0..) |spec, i| {
        bars[i] = mp.add(mpb.ProgressBar.new(512));
        const template = std.fmt.allocPrint(
            u.allocator,
            "{{prefix:.bold}}▕{{bar:.{s}}}▏{{msg}}",
            .{spec.color},
        ) catch "";
        var style = try mpb.ProgressStyle.withTemplate(template);
        style.progressChars(spec.chars);
        bars[i].setStyle(style);
        bars[i].setPrefix(spec.prefix);
    }
    defer {
        for (&bars) |*bar| bar.deinit();
    }

    var threads: [STYLES.len]std.Thread = undefined;
    for (&bars, 0..) |*bar, i| {
        threads[i] = try std.Thread.spawn(.{}, barWorker, .{ io, bar.clone(), 0x1000 + i });
    }
    for (threads) |thread| thread.join();
}
