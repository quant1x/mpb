// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

// 对应上游 examples/multi.rs：MultiProgress 的并发更新与 Println。
package main

import (
	"fmt"
	"sync"
	"time"

	"github.com/quant1x/mpb"
)

func runMulti() {
	m := mpb.NewMultiProgress()
	sty, err := mpb.ProgressStyleWithTemplate("[{elapsed_precise}] {bar:40.cyan/blue} {pos:>7}/{len:7} {msg}")
	if err != nil {
		panic(err)
	}
	sty = sty.ProgressChars("##-")

	n := uint64(200)
	pb := m.Add(mpb.New(n))
	pb.SetStyle(sty)
	pb.SetMessage("todo")

	pb2 := m.Add(mpb.New(n))
	pb2.SetStyle(sty)
	pb2.SetMessage("finished")

	pb3 := m.InsertAfter(pb2, mpb.New(1024))
	pb3.SetStyle(sty)

	if err := m.Println("starting!"); err != nil {
		panic(err)
	}

	var fastWg sync.WaitGroup
	fastWg.Add(1)
	go func() {
		defer fastWg.Done()
		for i := uint64(0); i < 1024; i++ {
			time.Sleep(2 * time.Millisecond)
			pb3.SetMessage(fmt.Sprintf("item #%d", i+1))
			pb3.Inc(1)
		}
		if err := m.Println("pb3 is done!"); err != nil {
			panic(err)
		}
		pb3.FinishWithMessage("done")
	}()

	var innerWg sync.WaitGroup
	for i := uint64(0); i < n; i++ {
		time.Sleep(15 * time.Millisecond)
		if i == n/3 {
			time.Sleep(2 * time.Second)
		}
		pb.Inc(1)
		innerWg.Add(1)
		go func(seed uint64) {
			defer innerWg.Done()
			rng := newExampleRng(0x2000 + seed)
			time.Sleep(time.Duration(rng.rangeU64(1000, 5000)) * time.Millisecond)
			pb2.Inc(1)
		}(i)
	}

	pb.FinishWithMessage("all jobs started")
	innerWg.Wait()
	fastWg.Wait()
	pb2.FinishWithMessage("all jobs done")
	if err := m.Clear(); err != nil {
		panic(err)
	}
}
