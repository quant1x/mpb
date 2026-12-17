// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/cargo.rs：模仿 cargo 编译时的输出（并不真的调用 cargo）。
// 4 个 worker 并发地取 crate 列表并直接更新共享进度条。
package main

import (
	"fmt"
	"os"
	"strings"
	"sync"
	"time"

	"github.com/quant1x/mpb"
	"golang.org/x/term"
)

type crate struct {
	name    string
	version string
}

var crates = []crate{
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
}

// number of cpus
const numCPUs = 4

// greenBold 对应 console 的 Style::new().green().bold()。
// 注意要先补白再套样式：Rust 的 {:>12} 作用在 apply_to() 之后，可见宽度仍是 12。
func greenBold(s string) string { return "\x1b[1;32m" + s + "\x1b[0m" }

// termWidth 对应 Rust 的 Term::stdout().size().1（列数）；拿不到就按 80 算。
func termWidth() int {
	w, _, err := term.GetSize(int(os.Stdout.Fd()))
	if err != nil || w <= 0 {
		return 80
	}
	return w
}

func runCargo() {
	start := time.Now()

	// mimic cargo progress bar although it behaves a bit different
	// note that bar size is fixed unlike cargo which is dynamic
	// and also the truncation in cargo uses trailers (`...`)
	tpl := "{prefix:>12.cyan.bold} [{bar:57}] {pos}/{len}"
	if termWidth() > 80 {
		tpl = "{prefix:>12.cyan.bold} [{bar:57}] {pos}/{len} {wide_msg}"
	}
	pb := mpb.New(uint64(len(crates)))
	sty, err := mpb.ProgressStyleWithTemplate(tpl)
	if err != nil {
		panic(err)
	}
	sty = sty.ProgressChars("=> ")
	pb.SetStyle(sty)
	pb.SetPrefix("Building")

	var (
		mu         sync.Mutex
		next       int
		processing = [numCPUs]int{-1, -1, -1, -1}
		rng        = newExampleRng(0xC0FFEE)
	)

	var wg sync.WaitGroup
	for slot := 0; slot < numCPUs; slot++ {
		wg.Add(1)
		go func(slot int) {
			defer wg.Done()
			for {
				mu.Lock()
				if next >= len(crates) {
					mu.Unlock()
					break
				}
				index := next
				next++
				processing[slot] = index

				names := make([]string, 0, numCPUs)
				for _, current := range processing {
					if current >= 0 {
						names = append(names, crates[current].name)
					}
				}

				// last compile and linking is always slow, let's mimic that
				var wait uint64
				if index+1 == len(crates) {
					wait = rng.rangeU64(1000, 2000)
				} else {
					wait = rng.rangeU64(250, 1000)
				}
				mu.Unlock()

				pb.SetMessage(strings.Join(names, ", "))
				current := crates[index]
				pb.Println(fmt.Sprintf("%s %s %s",
					greenBold(fmt.Sprintf("%12s", "Compiling")), current.name, current.version))
				time.Sleep(time.Duration(wait) * time.Millisecond)
				pb.Inc(1)
			}
		}(slot)
	}
	wg.Wait()

	pb.FinishAndClear()

	fmt.Printf("%s dev [unoptimized + debuginfo] target(s) in %s\n",
		greenBold(fmt.Sprintf("%12s", "Finished")), mpb.HumanDuration(time.Since(start)))
}
