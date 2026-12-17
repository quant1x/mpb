// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/finebars.rs：五条独立推进的进度条（每条不同粒度/颜色）。
package main

import (
	"fmt"
	"sync"
	"time"

	"github.com/quant1x/mpb"
)

func runFinebars() {
	styles := []struct {
		prefix string
		chars  string
		color  string
	}{
		{"Rough bar:", "█  ", "red"},
		{"Fine bar: ", "█▉▊▋▌▍▎▏  ", "yellow"},
		{"Vertical: ", "█▇▆▅▄▃▂▁  ", "green"},
		{"Fade in:  ", "█▓▒░  ", "blue"},
		{"Blocky:   ", "█▛▌▖  ", "magenta"},
	}

	m := mpb.NewMultiProgress()

	var wg sync.WaitGroup
	for index, s := range styles {
		pb := m.Add(mpb.New(512))
		sty, err := mpb.ProgressStyleWithTemplate(
			fmt.Sprintf("{prefix:.bold}▕{bar:.%s}▏{msg}", s.color))
		if err != nil {
			panic(err)
		}
		sty.SetProgressChars(s.chars)
		pb.SetStyle(sty)
		pb.SetPrefix(s.prefix)

		rng := newExampleRng(0x1000 + uint64(index))
		wait := time.Duration(rng.rangeU64(10, 30)) * time.Millisecond
		wg.Add(1)
		go func() {
			defer wg.Done()
			for i := 0; i < 512; i++ {
				time.Sleep(wait)
				pb.Inc(1)
				pb.SetMessage(fmt.Sprintf("%3d%%", 100*i/512))
			}
			pb.FinishWithMessage("100%")
		}()
	}

	wg.Wait()
}
