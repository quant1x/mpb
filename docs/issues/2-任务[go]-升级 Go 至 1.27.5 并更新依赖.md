# 任务[go]:升级 Go 至 1.27.5 并更新依赖

| 属性 | 值 |
| --- | --- |
| 状态 | closed |
| 标签 | kind/任务, status/已完成 |
| 里程碑 | - |
| 创建 | 2026-12-16 |
| 关闭 | 2026-12-16 |
| 链接 | https://codeberg.org/quant1x/mpb/issues/2 |

## 正文

### 背景

全量测试各语言 16 个示例时，Go 模块的 go 指令仍为 1.27.3，而本地工具链已是 1.27.5；`go list -m -u all`
显示若干依赖有可用新版本。

### 需求

- 将 `go.mod` 的 go 指令改为 1.27.5。
- 更新 `go.mod` / `go.sum` 中的依赖到可用新版本（go-runewidth v0.0.33、golang.org/x/sys v0.51.0、
  golang.org/x/term v0.49.0 等），保持公开 API 与示例行为不变。

### 不在本次范围

- 不改其它语言实现与示例语义。
- 不手工改版本号或 `CHANGELOG.md`。

### 验收

- `go build ./...`、`go test ./...` 通过。
- `go list -m all` 显示目标依赖版本。
- 16 个 Go 示例全部退出码 0。

## 评论（1）

- 2026-12-16：已升级 go 指令至 1.27.5，依赖更新为 go-runewidth v0.0.33、golang.org/x/term v0.49.0、
  golang.org/x/sys v0.51.0。`go build ./...`、`go test ./...` 通过，16 个 Go 示例全部退出码 0。

## 落地

- `go.mod`：go 1.27.5；go-runewidth v0.0.33、golang.org/x/term v0.49.0、golang.org/x/sys v0.51.0；
  `go.sum` 同步。
- 验证：`go build ./...`、`go test ./...` 通过；16 个 Go 示例全部退出码 0。
