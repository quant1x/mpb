// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/tokio.rs：定时器驱动进度条。
package main

import (
	"time"

	"github.com/quant1x/mpb"
)

func runTokio() {
	// Plain progress bar, totaling 1024 steps.
	const steps = 1024
	pb := mpb.New(steps)

	// The upstream example drives a tokio interval; the same 5ms cadence is
	// expressed here with a plain sleep loop.
	for i := 0; i < steps; i++ {
		time.Sleep(5 * time.Millisecond)
		pb.Inc(1)
	}

	pb.Finish()
}
