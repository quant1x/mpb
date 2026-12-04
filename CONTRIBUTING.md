# mpb — 协作规范

多语言进度条库：以 Rust 的 [indicatif](https://github.com/console-rs/indicatif)（0.18.6，commit `3adb05c`）
为唯一语义基准，用 Go / Python / C++ / Zig 做独立移植；Rust 侧本仓只提供薄 crate（`pub use indicatif::*`）。

## 目录

| 节 | 内容 |
| --- | --- |
| [1](#1-语言角色) | 语言角色 |
| [2](#2-语言与版本基线) | 语言与版本基线 |
| [3](#3-目录与多语言布局) | 目录与多语言布局 |
| [4](#4-命名与契约) | 命名与契约 |
| [5](#5-代码规范) | 代码规范 |
| [6](#6-文档规范) | 文档规范 |
| [7](#7-工单与台账) | 工单与台账 |
| [8](#8-编码与提交) | 编码与提交 |
| [9](#9-版本与发布) | 版本与发布 |

## 1. 语言角色

- **Rust（indicatif）是语义基准**：进度条的状态机、多进度条渲染、样式与模板语法都以它为准。
- **Python / Go / C++ / Zig 是移植**：接口与行为跟基准一致；语言惯用法（错误返回、内存管理、并发原语）
  按各自语言写，不为「看起来一样」扭曲本语言写法。
- **本仓的 Rust 代码是薄封装**（`lib.rs` 里 `pub use indicatif::*`），不重写语义。

## 2. 语言与版本基线

| 语言 | 基线 |
| --- | --- |
| Rust | 由 `rust-toolchain.toml` 锁定（edition 2024） |
| Go | `go.mod` 声明的版本 |
| Python | `pyproject.toml` 的 `requires-python` |
| C++ | `CMakeLists.txt` 的 `CMAKE_CXX_STANDARD`；依赖由 `conanfile.py` 管 |
| Zig | `build.zig.zon` 的 `minimum_zig_version` |

版本号只在清单文件里出现一次，由发版工具写入。

## 3. 目录与多语言布局

### 3.1 根即包

源码平铺在仓库根目录，**不为语言另建目录**。

### 3.2 同一功能平铺、同名不同后缀

一个功能一组文件，基名相同：

```
format.go      format.py      format.cpp      format.h      format.zig
state.go       state.py       state.cpp       state.h       state.zig
progress_bar.*  multi.*  style.*  draw_target.*  in_memory.*  term_like.*  iter.*
```

- 新增功能：五种语言各建一个同名文件，基名一致；某语言暂缺时在该语言侧留 TODO 并登记 Issue，不留空实现。
- 示例同构：`examples/main.{go,py,cpp,zig,rs}`。

### 3.3 `temp/` 是垃圾站

临时脚本、探针、导出的中间产物落 `temp/`，不入库、不进提交；文档与提交信息不引用其路径。

## 4. 命名与契约

- 函数与变量按各语言惯例：Python / Go / Rust 一律 `snake_case`（Go 未导出符号与局部变量也用小写蛇形，
  与基准语义名对齐；导出符号按 Go 惯例大写），C++ 成员与函数 `snake_case`，类型 `PascalCase`。
- 语义名跨语言一致：同一个能力在各语言用同一个名字（`set_style`）；Go 的导出符号因语言要求写成
  `SetStyle`，属字形差异，文档、注释与提交信息里一律用 `set_style`。
- 公开 API 的口径（默认行为、失败约定）以基准为准，跨语言差异写进 `README.md` 的对照表，不藏在注释里。

## 5. 代码规范

### 5.1 注释

注释回答「这是什么、怎么做」；不写「原来是 X、现在改成 Y」这类变更叙事，写进提交信息。

### 5.2 内存与资源

指针 / 引用 / 句柄的释放路径必须显式（C++ RAII、Zig `defer`、Go 的 `Close`、Python 上下文管理），
多进度条的并发渲染要说明锁的作用域。

### 5.3 调试开关

行为决策归模块自己；公开 API 不暴露「做不做」开关。仅为调试保留的开关命名 `debug_*`，默认值即生产行为。

### 5.4 幂等与重复触发

渲染、刷新、终止这类可被重复调用的路径要做到重复执行结果一致；做不到的在模块 `.md` 或 `README.md` 写明。

## 6. 文档规范

- `README.md` 是唯一总入口：语言表、各语言构建 / 测试命令、示例清单，改代码同批改它。
- 本仓**没有模块级 `.md`**；新增模块时若语义复杂（状态机、渲染时序），在同目录加 `<模块>.md` 并在此处登记。
- 文档里的字母与数字一律半角，全角只留给汉字与中文标点。

## 7. 工单与台账

每项任务先在 Codeberg（`quant1x/mpb`）建一张 Issue，再动代码。

- **标题模板** `type[scope]:一句话`（半角冒号）：`type` 取 `特性` / `缺陷` / `任务` / `文档`（对应本体
  `type/feature|bug|task|docs`）；`scope` 取模块名（`progress_bar` / `multi` / `style` / `docs` / `ci`）。
- **正文四段**：背景 / 需求 / 不在本次范围 / 验收（命令与可观察结果，空着等于没定义完成）。
- **`docs/issues/<工单号>-<标题>.md` 是本地台账**（首次建单时创建该目录）：本地是源，平台上的 issue 是
  它的镜像，随代码一起提交。
  - 命名：编号原样放最前、不补零（编号由建单接口返回，本地不预分配、不猜、不递推）；其后接标题原文，
    非法字符 `\ / : * ? " < > |` 与半角括号换成 `-`，连续 `-` 合并。
  - 结构：标题 → 属性表（状态 / 标签 / 里程碑 / 创建 / 关闭 / 链接）→ `## 正文` → `## 评论（N）`，
    评论按时间追加、不删旧条。

五步，多轮调整重复 3→4→5：

| 步 | 做什么 | 落点 |
| --- | --- | --- |
| 1 | 建本地台账：正文四段起草 | `docs/issues/draft-<slug>.md` |
| 2 | 建 issue：`labs-git-issue create --title … --body-file`；拿返回值把草稿改名为 `<工单号>-<标题>.md`，属性表与索引补全 | 平台 + 台账 |
| 3 | 实现 | 代码 |
| 4 | 补台账：正文直接改文件，新评论追加到 `## 评论` 之下 | 台账 |
| 5 | 同步平台：正文 `edit --body-file`，评论 `comment --body` | 平台 |

**台账是源**：改口径先改台账再同步。**不从平台导入**：导出不是常规步骤（会整份覆盖台账），只在补回
从未手改的历史单时用。工具为 `labs-git-issue`（不传 `--host` / `--repo`，按 `origin` 识别），令牌取
环境变量 `CODEBERG_TOKEN`。

## 8. 编码与提交

- 源码 UTF-8 无 BOM、LF；`.bat` / `.cmd` 例外（GBK + CRLF，禁 BOM）。
- 提交信息中文，主题 `type[language]:summary`（`language` 取 `go` / `python` / `cpp` / `zig` / `rust` / `multi`），
  正文 `- ` 分条，**首条写工单号**。
- 不得含版本号、tag、发布信息，不得带 `Co-authored-by` 或 AI 署名。
- Windows 下中文提交信息写 `.git/commit-msg.tmp` 后 `git commit -F`，不要用 `-m`。

## 9. 版本与发布

- 版本号与 `CHANGELOG.md` 由 quant1x/auto-changelog 在发版时写入 `Cargo.toml`、`build.zig.zon` 等清单，
  **不手工维护**；`CHANGELOG.md` 不手工编辑。
- C++ 侧版本由 `git_tag_info.cmake` 与 conan 的 `set_version` 取自 tag，不写死在源码里。
