// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

const std = @import("std");
const u = @import("util.zig");
const mpb = u.mpb;

pub fn run(io: std.Io) !void {
    var mp = mpb.MultiProgress.init();
    defer mp.deinit();

    var style = try mpb.ProgressStyle.withTemplate(
        "[{elapsed_precise}] {bar:40.cyan/blue} {pos:>7}/{len:7} {msg}",
    );
    style.progressChars("##-");

    const n: u64 = 200;

    var pb = mp.add(mpb.ProgressBar.new(n));
    defer pb.deinit();
    pb.setStyle(style);
    pb.setMessage("todo");

    var pb2 = mp.add(mpb.ProgressBar.new(n));
    defer pb2.deinit();
    pb2.setStyle(style);
    pb2.setMessage("finished");

    var pb3 = mp.insertAfter(pb2, mpb.ProgressBar.new(1024));
    defer pb3.deinit();
    pb3.setStyle(style);

    mp.println("starting!");

    var pb3_thread = try std.Thread.spawn(.{}, pb3Worker, .{ io, &mp, pb3.clone() });

    var job_threads: [n]std.Thread = undefined;
    var i: u64 = 0;
    while (i < n) : (i += 1) {
        u.sleepMs(io, 15);
        if (i == n / 3) u.sleepSecs(io, 2);
        pb.inc(1);
        job_threads[i] = try std.Thread.spawn(.{}, slowJob, .{ io, pb2.clone(), 0x2000 + i });
    }
    pb.finishWithMessage("all jobs started");

    for (job_threads) |thread| thread.join();
    pb3_thread.join();
    pb2.finishWithMessage("all jobs done");
    mp.clear();
}

fn pb3Worker(io: std.Io, mp: *mpb.MultiProgress, handle: mpb.ProgressBar) void {
    var bar = handle;
    defer bar.deinit();

    var i: u64 = 0;
    while (i < 1024) : (i += 1) {
        u.sleepMs(io, 2);
        const message = std.fmt.allocPrint(u.allocator, "item #{d}", .{i + 1}) catch "";
        bar.setMessage(message);
        bar.inc(1);
    }
    mp.println("pb3 is done!");
    bar.finishWithMessage("done");
}

fn slowJob(io: std.Io, handle: mpb.ProgressBar, seed: u64) void {
    var bar = handle;
    defer bar.deinit();

    var rng = u.Rng.init(seed);
    u.sleepMs(io, rng.range(1000, 5000));
    bar.inc(1);
}
