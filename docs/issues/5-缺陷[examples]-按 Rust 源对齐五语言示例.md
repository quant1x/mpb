# 缺陷[examples]:按 Rust 源对齐五语言示例

| 属性 | 值 |
| --- | --- |
| 状态 | closed |
| 标签 | kind/缺陷, status/已完成 |
| 里程碑 | - |
| 创建 | 2026-12-17 |
| 关闭 | 2026-12-17 |
| 链接 | https://codeberg.org/quant1x/mpb/issues/5 |

## 正文

### 背景

五语言示例与 `examples/*.rs` 语义基线存在偏差：

- `iterator` 的 Go/C++/Python 额外输出 `done`，Zig `finish()` 后残留三条进度条，Rust 清屏收尾；
- `cargo` 的随机来源与并发模型不一致，Zig 的 `Compiling`/`Finished` 行缺少 12 列右对齐；
- `multi` 只有 Rust/Zig 设置 `item #N` 消息，Go/C++/Python 为空，Zig 用单 worker 均匀推进；`-capture` 选项仅 Python/Go/C++ 存在；
- `finebars` 的等待区间与并发节奏不一致，Zig 为顺序齐步走；
- `multi-tree-ext` 的完成标记 `✔` 在 Zig 中缺少绿色样式，`multi.zig` 未把对齐方式写入 `DrawState`，`--bottom-alignment` 位置偏移；
- `yarnish` 的随机源、包选择次数、emoji 回退与结尾空格不一致；
- `fastbar` 耗时格式不一致；`cargowrap` 的 Zig 回放硬编码输出、其它语言输出与 tick 语义不一致；
- 除 Rust 外的示例使用非确定性随机源，无法与 `support.rs` 的确定性 LCG 对照。

### 需求

- 修复 Python/Go/C++/Zig 的 `tick` 公共入口缺口，修复 Go `SafeBarState` 锁范围与 `multi.zig` 对齐传递；
- 以 `examples/*.rs` 为基线对齐五语言示例的模板、进度字符、延时、消息、收尾、输出格式、emoji 回退与确定性 LCG 种子/调用顺序；
- 补齐 `term_like` 的 emoji 能力判定与回退，使 `yarnish` 与 Rust `console::Emoji` 一致；
- 同步 `README.md` 中示例与随机数相关描述。

### 不在本次范围

- 不改变 Rust 侧封装角色与公开 API 的已有默认行为（仅补齐 `tick` 等缺口）；
- 不改竞争语义之外的核心渲染逻辑，不改 `CHANGELOG.md` 与版本号；
- 不纳入 GIF/截图产物。

### 验收

- 五语言示例构建通过；
- 17 个示例在 80×25 终端中五门最终归一化画面一致，除 `cargo` 并发行序与耗时；
- `iterator` 五门清屏、`cargo` 12 列右对齐、`multi` 的 `item #N`、`multi-tree-ext` 绿色 `✔` 与底部对齐、`yarnish` emoji 回退与空格、`finebars`/`multi` 并发节奏符合 Rust 源；
- 五语言测试、格式与静态检查通过。

## 评论（1）

- 2026-12-17：已补齐 `tick` 与 `term_like` emoji 回退，按 Rust 基线对齐五语言示例，并通过 85 次 ConPTY 捕获、五语言测试及静态检查；实际提交号见平台评论。

## 落地

- 核心：`progress_bar.py` / `.go` / `.h` / `.cpp` 补 `tick`；`state.go` 将 `SafeBarState` 状态操作与绘制纳入完整锁；`multi.zig` 传递 `alignment`；`term_like` 五门补 `wants_emoji` / `emoji_or_fallback` 及 Python 导出。
- 示例：新增 `examples/support.{py,go,h}` 统一确定性 LCG 与 Rust `Duration` Debug 格式；按 `examples/*.rs` 对齐 `iterator` / `cargo` / `cargowrap` / `finebars` / `multi` / `multi-tree` / `multi-tree-ext` / `yarnish` 等五门示例；`examples/main.py` 按 `__package__` 解析，支持安装后 `python -m mpb.examples <example>`。
- 文档：`README.md` 同步 Python 示例入口、确定性随机数与五门真实 `cargo build --release` 说明。
- 验证：17 示例 × 5 门共 85 次 80×25 ConPTY 捕获均 `exit=0`，除 `cargo` 并发行序外最终归一化画面五门一致；`multi-tree-ext --bottom-alignment` 位置与绿色 `✔` 一致、`iterator` 五门清屏、`yarnish` emoji 回退一致；`go test ./...`、`go vet ./...`、`pytest` 65 项、`mpb_tests`、`cargo test`、`zig build test`、ruff（改动示例）、gofmt、clang-format、rustfmt、zig fmt 与 `git diff --check` 通过。
- 关单：见平台评论。
