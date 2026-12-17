// Copyright (C) 2026 Quant1X <wangfengxy@sina.cn>
// SPDX-License-Identifier: MIT

package main

import (
	"fmt"
	"strings"
	"time"
)

// exampleRng mirrors the Rust examples' deterministic 64-bit LCG.
type exampleRng struct {
	state uint64
}

func newExampleRng(seed uint64) *exampleRng {
	return &exampleRng{state: seed}
}

func (r *exampleRng) next() uint64 {
	r.state = r.state*6364136223846793005 + 1442695040888963407
	return r.state >> 33
}

// rangeU64 returns min..max, upper bound exclusive.
func (r *exampleRng) rangeU64(min, max uint64) uint64 {
	if max <= min {
		return min
	}
	return min + r.next()%(max-min)
}

func pickOf[T any](r *exampleRng, items []T) T {
	return items[r.next()%uint64(len(items))]
}

func fractionDigits(part, divisor uint64, limit int) string {
	var b strings.Builder
	for part > 0 && b.Len() < limit {
		b.WriteByte(byte('0' + part/divisor))
		part %= divisor
		divisor /= 10
	}
	return b.String()
}

// debugDuration formats d like Rust's Duration Debug ({:?}).
func debugDuration(d time.Duration) string {
	ns := uint64(d)
	if ns >= 1_000_000_000 {
		secs, rem := ns/1_000_000_000, ns%1_000_000_000
		frac := fractionDigits(rem, 100_000_000, 9)
		if frac != "" {
			return fmt.Sprintf("%d.%ss", secs, frac)
		}
		return fmt.Sprintf("%ds", secs)
	}
	if ns >= 1_000_000 {
		millis, rem := ns/1_000_000, ns%1_000_000
		frac := fractionDigits(rem, 100_000, 6)
		if frac != "" {
			return fmt.Sprintf("%d.%sms", millis, frac)
		}
		return fmt.Sprintf("%dms", millis)
	}
	if ns >= 1_000 {
		micros, rem := ns/1_000, ns%1_000
		frac := fractionDigits(rem, 100, 3)
		if frac != "" {
			return fmt.Sprintf("%d.%sµs", micros, frac)
		}
		return fmt.Sprintf("%dµs", micros)
	}
	return fmt.Sprintf("%dns", ns)
}
