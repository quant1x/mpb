# 缺陷[zig]:修复 sleepMicros 整数溢出

| 属性 | 值 |
| --- | --- |
| 状态 | closed |
| 标签 | kind/缺陷, status/已完成 |
| 里程碑 | - |
| 创建 | 2026-12-16 |
| 关闭 | 2026-12-16 |
| 链接 | https://codeberg.org/quant1x/mpb/issues/3 |

## 正文

### 背景

全量测试各语言 16 个示例时，Zig 的 `long-spinner` 以退出码 134（Abort trap: 6）中止，
panic 位于 `util.zig:73` 的整数溢出。

### 需求

修复 `@min(us, 3600 * std.time.us_per_s)` 被推断为窄整型、随后乘 `std.time.ns_per_us` 溢出的问题，
使 5 秒睡眠及任意合法微秒值都不溢出，行为与其它语言一致。

### 不在本次范围

- 不改其它语言实现，不改公开 API。

### 验收

- `zig build`、`zig build test` 通过。
- 16 个 Zig 示例全部退出码 0，含 `long-spinner`。

## 评论（1）

- 2026-12-16：已将 `sleepMicros` 与 `winSleepMicros` 的 `clamped` 显式标注为 `u64`，消除窄整型乘法溢出。
  `zig build`、`zig build test` 通过，16 个 Zig 示例全部退出码 0，含 `long-spinner`。

## 落地

- `util.zig:72`、`util.zig:87`：`clamped` 显式标注 `u64`，避免 `@min` 推断窄整型后乘法溢出。
- 验证：`zig build`、`zig build test` 通过；16 个 Zig 示例全部退出码 0，含 `long-spinner`。
