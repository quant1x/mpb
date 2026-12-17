// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

//! Spinner + message updates while `cargo build --release` streams stderr.

const std = @import("std");
const u = @import("util.zig");
const mpb = u.mpb;

pub fn run(io: std.Io) !void {
    const started = mpb.util.nowNs();
    u.println(io, "Compiling package in release mode...");

    var pb = mpb.ProgressBar.newSpinner();
    defer pb.deinit();

    pb.enableSteadyTick(200 * std.time.ns_per_ms);

    var style = try mpb.ProgressStyle.withTemplate("{spinner:.dim.bold} cargo: {wide_msg}");
    style.tickChars("/|\\- ");
    pb.setStyle(style);

    var child = try std.process.spawn(io, .{
        .argv = &.{ "cargo", "build", "--release" },
        .stderr = .pipe,
    });
    defer child.kill(io);

    const stderr = child.stderr orelse unreachable;
    var buffer: [4096]u8 = undefined;
    var reader = stderr.readerStreaming(io, &buffer);
    while (true) {
        const line = (reader.interface.takeDelimiter('\n') catch |err| return err) orelse break;
        const stripped = std.mem.trim(u8, line, " \t\r\n");
        if (stripped.len > 0) pb.setMessage(stripped);
        pb.tick();
    }
    _ = try child.wait(io);

    pb.finishAndClear();
    u.printFmt(io, "Done in {s}", .{mpb.format.humanDuration(u.allocator, mpb.util.nowNs() - started, false)});
}
