# AGENTS.md — 智能体入口

本文件是 AI 编码助手在本仓库工作时的入口；规范全集在 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 1. 开工前必读

| 顺序 | 文件 | 作用 |
| --- | --- | --- |
| 1 | 本文件 | 硬约束与常用命令 |
| 2 | [CONTRIBUTING.md](CONTRIBUTING.md) | 语言角色、布局、命名、文档、测试、工单、提交 |
| 3 | [README.md](README.md) | 各语言的构建 / 测试命令与示例 |

## 2. 硬约束

| # | 规则 | 细则 |
| --- | --- | --- |
| 1 | **Rust（indicatif 0.18.6）是语义基准**，Go / Python / C++ / Zig 是独立移植，行为以基准为准，不各写一套语义 | §1、§2 |
| 2 | **同一功能在各语言里同目录、同基名**（`format.go` / `format.py` / `format.cpp` / `format.zig` / `format.h`），新增一种语言就补齐该组文件 | §3.2 |
| 3 | **注释只说实现**（是什么、怎么做）；变更叙事写进提交信息 | §5 |
| 4 | **先建单再动手**，工单台账在 `docs/issues/`，本地是源、平台是镜像；台账与代码同批提交，落地小节不写自身提交号，收尾即关单 | §7 |
| 5 | **不开调试后门**：公开 API 不暴露「做不做」开关，调试开关一律 `debug_` 前缀 | §5.3 |
| 6 | **源码 UTF-8 无 BOM、LF**；`.githooks/` 已提供 `pre-commit`（拦 BOM）与 `commit-msg`（拦乱码与 AI 署名），首次 clone 后执行 `git config core.hooksPath .githooks` | §8 |
| 7 | 版本号与 `CHANGELOG.md` 由 quant1x/auto-changelog 生成，**不手工改** | §9 |

## 3. 常用命令

| 语言 | 构建 | 测试 |
| --- | --- | --- |
| Go | `go build ./...` | `go test ./...` |
| Python | `pip install -e .` | `python -m pytest` |
| C++ | `cmake -S . -B build -DCMAKE_BUILD_TYPE=Release` 后 `cmake --build build -j` | `ctest --test-dir build --output-on-failure` |
| Zig | `zig build` | `zig build test` |
| Rust | `cargo build` | `cargo test` |

本仓没有 CI，上述命令来自 README，交付前逐条实跑。

## 4. 文件编码与行尾约定

- 源码一律 **UTF-8 无 BOM、LF**；`.bat` / `.cmd` 是唯一例外（GBK + CRLF，**禁 BOM**）。
- `.githooks/pre-commit`（`text_check.py`）会拦本次新增行里混入的 BOM，`commit-msg`（`commit_msg_check.py`）
  会拦提交信息的 GBK 乱码与 `Co-authored-by` / AI 署名。首次 clone 后执行 `git config core.hooksPath .githooks`。
- **工具回写陷阱**：编辑器插件、`Set-Content`、跨平台拷贝可能把整份文件改成 CRLF 或加 BOM，而可见字符一字未变
  —— 症状是 `git status` 报整个文件被改动、`git diff` 却为空。修法按仓库口径重新检出，不要手工另存。
- BOM 要按字节全文查，只看文件头三字节会漏掉被拼进中间的那种。

## 5. 交付前自检

1. **跨语言同步**：本次改动涉及的每种语言都改了同名文件，行为一致（以 Rust 基准为准）。
2. **用例**：对应语言的用例已补/已改，受影响语言的测试命令至少跑过一遍。
3. **文档**：`README.md` 的语言表与命令若变，同批更新；`CONTRIBUTING.md` 的布局表补新文件。
4. **台账**：对应 Issue 的台账随代码同批提交（正文、评论、落地说明、状态行 `closed` + `status/done`）；落地小节不写自身提交号，实际 `<sha>` 由平台评论承载，并同步关单。
5. **编码**：无 BOM、LF；提交信息中文、主题 `type[language]:summary`、正文首条写工单号。
